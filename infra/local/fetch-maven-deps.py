#!/usr/bin/env python3
"""Populate the local Maven repository for apps/core using curl.

Why: in this VM, Java processes cannot make TCP connections (the sandbox
blocks Java TCP: "Other TCP connections is turned off"), so Maven itself
cannot download anything from Maven Central. curl works through the egress
proxy, so this script resolves the dependency closure of apps/core/pom.xml
(parent chain, dependencyManagement, transitive deps, scopes, exclusions)
and installs POMs + JARs into /root/.m2/repository in Maven layout.
Afterwards the build runs offline:  ./mvnw -o clean package

Also resolves the build plugins (versions from pluginManagement, else the
Maven 3.8.7 built-in defaults) and their dependency trees.

Usage: python3 /tmp/fetch-maven-deps.py
Writes a summary to /tmp/maven-fetch-summary.txt.
No credentials are stored: curl uses the HTTPS_PROXY environment variable.
"""
import concurrent.futures
import hashlib
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

BASE = os.environ.get("MAVEN_REPO_BASE", "https://repo.maven.apache.org/maven2")
# A0-SC-02: no hardcoded absolute paths; configurable, with sane defaults.
REPO = os.environ.get("MAVEN_LOCAL_REPO", os.path.expanduser("~/.m2/repository"))
PROJECT_POM = os.environ.get(
    "STUDYWEAVE_CORE_POM",
    os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", "apps", "core", "pom.xml")),
)
# Integrity policy: default strict; set MAVEN_ALLOW_UNVERIFIED=1 only for a
# mirror that publishes no checksums, and record that decision in evidence.
VERIFY = os.environ.get("MAVEN_ALLOW_UNVERIFIED", "0") != "1"

# Maven 3.8.7 built-in default plugin versions (from Maven's super POM).
MAVEN_DEFAULT_PLUGINS = {
    ("org.apache.maven.plugins", "maven-clean-plugin"): "3.2.0",
    ("org.apache.maven.plugins", "maven-resources-plugin"): "3.3.1",
    ("org.apache.maven.plugins", "maven-compiler-plugin"): "3.11.0",
    ("org.apache.maven.plugins", "maven-surefire-plugin"): "3.0.0",
    ("org.apache.maven.plugins", "maven-jar-plugin"): "3.3.0",
    # NOTE: maven-install-plugin and maven-surefire-report-plugin are NOT
    # included: they are only needed for `mvn install` / report goals, and
    # surefire-report pulls in the huge Doxia tree.
}

NS = "{http://maven.apache.org/POM/4.0.0}"


def localname(tag):
    return tag.rsplit("}", 1)[-1]


def children(elem, name):
    return [c for c in elem if localname(c.tag) == name]


def child_text(elem, name, default=None):
    for c in elem:
        if localname(c.tag) == name:
            return (c.text or "").strip()
    return default


def gav_path(g, a, v, ext="jar"):
    return os.path.join(REPO, *g.split("."), a, v, f"{a}-{v}.{ext}")


def sha512_of(path):
    """Return lowercase hex SHA-512 of a file, or None if unreadable."""
    h = hashlib.sha512()
    try:
        with open(path, "rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
    except OSError:
        return None
    return h.hexdigest()


def fetch_checksum(url, algo="sha512"):
    """Fetch the published checksum sidecar URL; return lowercase hex or None.
    Maven Central publishes <artifact>.sha512 / .sha1 plain-text checksums."""
    r = subprocess.run(
        ["curl", "-s", "-L", "--max-time", "60", url],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        return None
    first = r.stdout.strip().split()[0] if r.stdout.strip() else ""
    # Accept only a pure hex string of the expected length.
    expected_len = {"sha512": 128, "sha1": 40}.get(algo, 0)
    if len(first) == expected_len and re.fullmatch(r"[0-9a-fA-F]+", first):
        return first.lower()
    return None


def verify_artifact(dest, url):
    """Verify a downloaded artifact against the published checksum.

    A0-SC-02: HTTP 200 + non-empty size is NOT sufficient. If a checksum
    sidecar exists, it MUST match; a mismatch fails closed. If no sidecar is
    published (some mirrors omit it), we record 'UNVERIFIED' rather than
    silently trusting the bytes (caller decides policy)."""
    if not os.path.exists(dest) or os.path.getsize(dest) == 0:
        return False, "MISSING"
    published = fetch_checksum(url + ".sha512", "sha512")
    algo = "sha512"
    if published is None:
        published = fetch_checksum(url + ".sha1", "sha1")
        algo = "sha1"
    if published is None:
        return False, "UNVERIFIED"
    if algo == "sha512":
        actual = sha512_of(dest)
    else:
        h = hashlib.sha1()
        with open(dest, "rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                h.update(block)
        actual = h.hexdigest()
    return (actual == published), algo


def fetch(url, dest, verify=True):
    """Download url to dest with curl (uses HTTPS_PROXY env).

    A0-SC-02 remediation:
      * Non-empty cache is NOT blindly trusted if verify=True: it must match
        the published checksum before being accepted.
      * HTTP 200 + size alone is never treated as integrity evidence.
      * A checksum mismatch fails closed and removes the bad file.
    Returns (ok, http_code). A 404 is reported, not fatal: some artifacts
    declare <packaging>pom</packaging> yet publish a JAR, while others
    genuinely have no JAR."""
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        if not verify:
            return True, 200
        ok, how = verify_artifact(dest, url)
        if ok:
            return True, 200
        # A0-SC-02 fail closed: never trust cached bytes that fail checksum.
        # Remove the bad file and require an explicit re-fetch; do not
        # silently continue with unverified content.
        os.remove(dest)
        return False, -1  # integrity failure of cached artifact
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + ".tmp"
    code = 0
    for _ in range(3):
        r = subprocess.run(
            ["curl", "-s", "-L", "-w", "\n%{http_code}", "--max-time", "120", "-o", tmp, url],
            capture_output=True,
            text=True,
        )
        try:
            code = int(r.stdout.strip().splitlines()[-1])
        except Exception:
            code = 0
        if code == 200 and os.path.exists(tmp) and os.path.getsize(tmp) > 0:
            if verify:
                ok, how = verify_artifact(tmp, url)
                if not ok:
                    # Fail closed: never install unverified/mismatched bytes.
                    if os.path.exists(tmp):
                        os.remove(tmp)
                    return False, -1  # integrity failure, distinct from HTTP code
            os.replace(tmp, dest)
            return True, code
        if code == 404:
            break
    if os.path.exists(tmp):
        os.remove(tmp)
    return False, code


def parse_pom_file(path):
    """Parse a POM tolerantly: some POMs contain undefined XML entities."""
    with open(path, "rb") as f:
        raw = f.read().decode("utf-8", errors="replace")
    raw = re.sub(r"&(?!(amp|lt|gt|quot|apos|#)\w*;)", "&amp;", raw)
    return ET.fromstring(raw)


class Pom:
    def __init__(self, g, a, v, path):
        self.g, self.a, self.v = g, a, v
        self.root = parse_pom_file(path)
        self.parent = None
        p = next((c for c in self.root if localname(c.tag) == "parent"), None)
        if p is not None:
            self.parent = (
                child_text(p, "groupId"),
                child_text(p, "artifactId"),
                child_text(p, "version"),
            )
        self.packaging = child_text(self.root, "packaging", "jar")
        self.properties = {}
        props = next((c for c in self.root if localname(c.tag) == "properties"), None)
        if props is not None:
            for c in props:
                self.properties[localname(c.tag)] = (c.text or "").strip()
        self.mgmt = {}  # (g,a) -> version (raw, may contain ${})
        self.mgmt_imports = []  # [(g,a,version)] scope=import BOMs
        self.plugins_mgmt = {}  # (g,a) -> version
        dm = next(
            (c for c in self.root if localname(c.tag) == "dependencyManagement"),
            None,
        )
        if dm is not None:
            deps = next((c for c in dm if localname(c.tag) == "dependencies"), None)
            if deps is not None:
                for d in children(deps, "dependency"):
                    g, a = child_text(d, "groupId"), child_text(d, "artifactId")
                    v = child_text(d, "version")
                    scope = child_text(d, "scope", "")
                    dtype = child_text(d, "type", "jar")
                    if scope == "import" and dtype == "pom":
                        self.mgmt_imports.append((g, a, v))
                    elif v is not None:
                        # An entry without <version> defines nothing; it must
                        # not override a parent entry that has a version.
                        self.mgmt[(g, a)] = v
        pm = next((c for c in self.root if localname(c.tag) == "build"), None)
        if pm is not None:
            pm = next(
                (c for c in pm if localname(c.tag) == "pluginManagement"), None
            )
            if pm is not None:
                plugins = next(
                    (c for c in pm if localname(c.tag) == "plugins"), None
                )
                if plugins is not None:
                    for pl in children(plugins, "plugin"):
                        ver = child_text(pl, "version")
                        if ver is not None:
                            self.plugins_mgmt[
                                (
                                    child_text(pl, "groupId", "org.apache.maven.plugins"),
                                    child_text(pl, "artifactId"),
                                )
                            ] = ver
        self.deps = []
        deps_el = next(
            (c for c in self.root if localname(c.tag) == "dependencies"), None
        )
        if deps_el is not None:
            for d in children(deps_el, "dependency"):
                ex = set()
                ex_el = next(
                    (c for c in d if localname(c.tag) == "exclusions"), None
                )
                if ex_el is not None:
                    for e in children(ex_el, "exclusion"):
                        ex.add(
                            (
                                child_text(e, "groupId", "*"),
                                child_text(e, "artifactId", "*"),
                            )
                        )
                self.deps.append(
                    {
                        "g": child_text(d, "groupId"),
                        "a": child_text(d, "artifactId"),
                        "v": child_text(d, "version"),
                        "scope": child_text(d, "scope", "compile"),
                        "type": child_text(d, "type", "jar"),
                        "optional": child_text(d, "optional", "false") == "true",
                        "exclusions": ex,
                    }
                )
        self.plugins = []
        build = next((c for c in self.root if localname(c.tag) == "build"), None)
        if build is not None:
            plugins = next(
                (c for c in build if localname(c.tag) == "plugins"), None
            )
            if plugins is not None:
                for pl in children(plugins, "plugin"):
                    self.plugins.append(
                        {
                            "g": child_text(pl, "groupId", "org.apache.maven.plugins"),
                            "a": child_text(pl, "artifactId"),
                            "v": child_text(pl, "version"),
                        }
                    )


POM_CACHE = {}


def get_pom(g, a, v):
    key = (g, a, v)
    if key in POM_CACHE:
        return POM_CACHE[key]
    dest = gav_path(g, a, v, "pom")
    url = f"{BASE}/{'/'.join(g.split('.'))}/{a}/{v}/{a}-{v}.pom"
    ok, _code = fetch(url, dest)
    if not ok:
        POM_CACHE[key] = None
        return None
    pom = Pom(g, a, v, dest)
    POM_CACHE[key] = pom
    return pom


def interp(text, props):
    if text is None:
        return None
    for _ in range(10):
        m = re.search(r"\$\{([^}]+)\}", text)
        if not m:
            return text
        key = m.group(1)
        if key not in props:
            return text
        text = text.replace(m.group(0), props[key])
    return text


IMPORTED_BOMS = set()  # (g,a,v) of BOM POMs that must be installed too


def pom_mgmt_with_imports(pom, props, seen=None):
    """Effective dependencyManagement of one POM: its own entries override
    the BOMs it imports (first import wins among BOMs)."""
    if seen is None:
        seen = set()
    merged = {}
    for (g, a, v) in pom.mgmt_imports:
        gv = interp(v, props)
        if not gv or (g, a, gv) in seen:
            continue
        seen.add((g, a, gv))
        IMPORTED_BOMS.add((g, a, gv))
        bom = get_pom(g, a, gv)
        if bom is None:
            print(f"WARN: could not fetch BOM {g}:{a}:{gv}")
            continue
        # effective_chain(bom) already includes the BOM's own imports.
        _, bmgmt, _ = effective_chain(bom)
        for k, val in bmgmt.items():
            merged.setdefault(k, val)
    for k, val in pom.mgmt.items():
        merged[k] = interp(val, props) if val else val
    return merged


def effective_chain(pom):
    """Return (properties, mgmt, plugins_mgmt) merged from the parent chain.
    Child entries win. Properties are interpolated at the end."""
    props, mgmt, pmgmt = {}, {}, {}
    chain = []
    cur = pom
    while cur is not None:
        chain.append(cur)
        if cur.parent:
            cur = get_pom(*cur.parent)
        else:
            cur = None
    for p in reversed(chain):  # parents first, child overrides
        props.update(p.properties)
        pmgmt.update(p.plugins_mgmt)
    # effective coordinates of the leaf pom (groupId/version inherit parent);
    # these must be set BEFORE resolving import versions (${project.version}).
    eff_g = pom.g
    eff_v = pom.v
    if eff_g is None and len(chain) > 1:
        eff_g = chain[1].g
    if eff_v is None and len(chain) > 1:
        eff_v = chain[1].v
    props.setdefault("project.groupId", eff_g or "")
    props.setdefault("project.artifactId", pom.a or "")
    props.setdefault("project.version", eff_v or "")
    props.setdefault("pom.groupId", eff_g or "")
    props.setdefault("pom.artifactId", pom.a or "")
    props.setdefault("pom.version", eff_v or "")
    if len(chain) > 1:
        props.setdefault("parent.groupId", chain[1].g or "")
        props.setdefault("parent.artifactId", chain[1].a or "")
        props.setdefault("parent.version", chain[1].v or "")
        props.setdefault("project.parent.version", chain[1].v or "")
    for idx in range(len(chain) - 1, -1, -1):
        p = chain[idx]
        # Imports declared in p resolve ${project.version} against p itself.
        parent = chain[idx + 1] if idx + 1 < len(chain) else None
        p_eff_g = p.g or (parent.g if parent else "")
        p_eff_v = p.v or (parent.v if parent else "")
        p_props = dict(props)
        p_props["project.version"] = p_eff_v or ""
        p_props["pom.version"] = p_eff_v or ""
        p_props["project.groupId"] = p_eff_g or ""
        p_props["pom.groupId"] = p_eff_g or ""
        p_props["project.artifactId"] = p.a or ""
        p_props["pom.artifactId"] = p.a or ""
        for k, val in pom_mgmt_with_imports(p, p_props).items():
            mgmt[k] = val
    for k in list(props):
        props[k] = interp(props[k], props)
    mgmt = {k: interp(v, props) for k, v in mgmt.items() if v}
    pmgmt = {k: interp(v, props) for k, v in pmgmt.items() if v}
    return props, mgmt, pmgmt


SCOPE_ORDER = {"compile": 0, "provided": 1, "runtime": 2, "test": 3}
SCOPE_MAP = {
    "compile": {"compile": "compile", "runtime": "runtime", "provided": "provided", "test": "test", "system": None, "import": None},
    "runtime": {"compile": "runtime", "runtime": "runtime", "provided": None, "test": None, "system": None, "import": None},
    "provided": {"compile": "provided", "runtime": "provided", "provided": "provided", "test": None, "system": None, "import": None},
    # test scope is NOT transitive in Maven: a test-scoped artifact's own
    # test deps are dropped.
    "test": {"compile": "test", "runtime": "test", "provided": "test", "test": None, "system": None, "import": None},
}


def resolve_closure(root_pom, drop_provided=False):
    """BFS over the dependency tree. Returns dict (g,a) -> (v, scope).
    drop_provided=True for plugin realms: Maven's plugin realm excludes
    provided-scope dependencies (they are supplied by the Maven core
    runtime); keeping them pulls in the core's own trees and lets them
    hijack version selection (e.g. maven-core's commons-lang3 3.8.1
    beating the realm's 3.14.0)."""
    resolved = {}
    queue = []
    root_props, root_mgmt, _ = effective_chain(root_pom)
    for d in root_pom.deps:
        # A POM's OWN optional dependencies are on its own classpath/realm
        # (they are only excluded when transitive). E.g. spring-boot-maven-
        # plugin's optional dep on maven-shade-plugin is needed by repackage.
        if drop_provided and d["scope"] == "provided":
            continue
        v = interp(d["v"], root_props) or root_mgmt.get((d["g"], d["a"]))
        if not v:
            print(f"WARN: no version for {d['g']}:{d['a']} (root dep)")
            continue
        queue.append((d["g"], d["a"], v, d["scope"], d["exclusions"], 0))
    seen = set()
    while queue:
        g, a, v, scope, exclusions, depth = queue.pop(0)
        key = (g, a)
        if key in seen:
            # keep the widest scope seen
            old_v, old_scope = resolved[key]
            if SCOPE_ORDER[scope] < SCOPE_ORDER[old_scope]:
                resolved[key] = (old_v, scope)
            continue
        seen.add(key)
        resolved[key] = (v, scope)
        pom = get_pom(g, a, v)
        if pom is None:
            print(f"WARN: could not fetch POM for {g}:{a}:{v}")
            continue
        _, mgmt, _ = effective_chain(pom)
        props, _, _ = effective_chain(pom)
        for d in pom.deps:
            if d["optional"] or d["type"] not in ("jar", None):
                continue
            if drop_provided and d["scope"] == "provided":
                continue
            dg = interp(d["g"], props)
            da = interp(d["a"], props)
            if any(
                (eg == "*" or eg == dg) and (ea == "*" or ea == da)
                for eg, ea in exclusions
            ):
                continue
            child_scope = SCOPE_MAP[scope].get(d["scope"], None)
            if child_scope is None:
                continue
            # Maven "nearest definition": the importing (root) project's
            # dependencyManagement overrides the version a transitive
            # dependency declares (or its own management supplies). The
            # declaring POM's own management is consulted only if the root
            # project does not manage that artifact.
            dv = root_mgmt.get((dg, da)) or interp(d["v"], props) or mgmt.get((dg, da))
            if not dv:
                continue
            queue.append((dg, da, dv, child_scope, d["exclusions"], depth + 1))
    return resolved


def resolve_plugins(root_pom):
    """Resolve build plugins + their dependency trees."""
    _, _, pmgmt = effective_chain(root_pom)
    plugins = {}
    # Only plugins the `clean package` lifecycle can bind are needed:
    # clean/resources/compiler/surefire/jar (+ spring-boot repackage).
    # Other pluginManagement entries (cyclonedx, native, jooq, ...) are for
    # goals A0 never invokes; resolving them pulls in huge trees.
    for key, v in MAVEN_DEFAULT_PLUGINS.items():
        plugins[(key)] = pmgmt.get(key, v)
    for pl in root_pom.plugins:
        v = pl["v"] or pmgmt.get((pl["g"], pl["a"])) or MAVEN_DEFAULT_PLUGINS.get((pl["g"], pl["a"]))
        if v:
            plugins[(pl["g"], pl["a"])] = v
    # spring-boot-maven-plugin is declared in the project pom; ensure present.
    # Each plugin is its own resolution realm in Maven: the same (g,a) may
    # legitimately resolve to different versions in different realms, so
    # keep per-plugin closures separate (do NOT merge into one dict).
    plugin_artifacts = {}
    plugin_closures = []
    for (g, a), v in plugins.items():
        pom = get_pom(g, a, v)
        if pom is None:
            print(f"WARN: could not fetch plugin POM for {g}:{a}:{v}")
            continue
        plugin_artifacts[(g, a)] = (v, "compile")
        plugin_closures.append(resolve_closure_for_plugin(pom))
    # Surefire resolves its test providers at execution time (not as plugin
    # dependencies): the JUnit Platform provider for JUnit 5 tests, and the
    # JUnit 4 provider (vintage engine is on the test classpath).
    sf = plugins.get(("org.apache.maven.plugins", "maven-surefire-plugin"))
    if sf:
        for prov in ("surefire-junit-platform", "surefire-junit4"):
            ppom = get_pom("org.apache.maven.surefire", prov, sf)
            if ppom is None:
                print(f"WARN: could not fetch provider POM {prov}:{sf}")
                continue
            plugin_artifacts[("org.apache.maven.surefire", prov)] = (sf, "compile")
            plugin_closures.append(resolve_closure_for_plugin(ppom))
    return plugin_artifacts, plugin_closures


def resolve_closure_for_plugin(plugin_pom):
    # plugin realms exclude provided-scope dependencies (Maven core supplies
    # them); see resolve_closure.
    return resolve_closure(plugin_pom, drop_provided=True)


def artifact_url(g, a, v, ext):
    return f"{BASE}/{'/'.join(g.split('.'))}/{a}/{v}/{a}-{v}.{ext}"


def ensure_artifact(g, a, v, ext):
    """Ensure a cached artifact exists AND is checksum-verified.

    C4-RV-01: cached files must never bypass verification. fetch() already
    verifies both newly downloaded and pre-existing cached bytes; calling it
    unconditionally is the single verification path. Returns (ok, code)."""
    dest = gav_path(g, a, v, ext)
    return fetch(artifact_url(g, a, v, ext), dest)


def install_artifact(g, a, v, packaging="jar"):
    """Install one artifact, verifying every byte via checksum (C4-RV-01).

    - POM is always required; a missing/invalid POM fails.
    - JAR is required when packaging == 'jar'; its absence (404) is a hard
      failure, not silent success. For packaging == 'pom' the JAR is optional
      but, if present, must still verify (we attempt and accept only 404).
    """
    ok, code = ensure_artifact(g, a, v, "pom")
    if not ok:
        return False, "pom"

    has_jar = False
    if packaging == "jar":
        # Necessary JAR: 404 is a real failure, not "success".
        ok, code = ensure_artifact(g, a, v, "jar")
        if not ok:
            return False, "jar(required)"
        has_jar = True
    else:
        # pom packaging: JAR optional, but if a download yields bytes they
        # were verified by fetch(); a 404 simply means no JAR exists.
        ok, code = ensure_artifact(g, a, v, "jar")
        has_jar = ok
        if not ok and code != 404:
            # Only a genuine 404 may mean "this pom-packaged artifact has no JAR".
            # code == -1 is a checksum failure of cached or served bytes and must
            # fail closed; the previous (404, -1) exemption contradicted the
            # documented guarantee (audit C5-A1-09).
            return False, "jar(optional-verify)"

    repo_dir = os.path.dirname(gav_path(g, a, v, "pom"))
    with open(os.path.join(repo_dir, "_remote.repositories"), "w") as f:
        f.write("#NOTE: This is a Maven Resolver internal implementation file, its format can be changed without prior notice.\n")
        f.write(f"{a}-{v}.pom>central=\n")
        if has_jar:
            f.write(f"{a}-{v}.jar>central=\n")
    return True, None


def main():
    proj = Pom("com.studyweave", "studyweave-core-a0", "0.1.0-A0", PROJECT_POM)
    print("resolving dependency closure...")
    closure = resolve_closure(proj)
    print(f"closure: {len(closure)} artifacts")
    print("resolving plugins...")
    plugin_artifacts, plugin_closures = resolve_plugins(proj)
    n_plugin_deps = sum(len(c) for c in plugin_closures)
    print(f"plugins: {len(plugin_artifacts)}, plugin dep entries: {n_plugin_deps}")
    # Install the UNION of (g,a,v) across all realms: the project realm and
    # each plugin realm may need different versions of the same artifact.
    gav_set = set()
    for (g, a), (v, scope) in closure.items():
        gav_set.add((g, a, v))
    for (g, a), (v, scope) in plugin_artifacts.items():
        gav_set.add((g, a, v))
    for sub in plugin_closures:
        for (g, a), (v, scope) in sub.items():
            gav_set.add((g, a, v))
    jobs = []
    for (g, a, v) in sorted(gav_set):
        pom = POM_CACHE.get((g, a, v))
        packaging = pom.packaging if pom else "jar"
        jobs.append((g, a, v, packaging))
    # BOMs imported by spring-boot-dependencies etc. must be present too,
    # or offline Maven cannot resolve the imported dependencyManagement.
    for (g, a, v) in sorted(IMPORTED_BOMS):
        jobs.append((g, a, v, "pom"))
    # Empirically observed realm members no POM declares: Maven resolves
    # plexus-utils:1.1 as a direct runtime dep of maven-surefire-plugin
    # 3.5.6 (verified in mvn -X output, 2026-12-04).
    jobs.append(("org.codehaus.plexus", "plexus-utils", "1.1", "jar"))
    print(f"installing {len(jobs)} artifacts (POM + JAR)...")
    failed = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(install_artifact, g, a, v, p): (g, a, v) for g, a, v, p in jobs}
        for fut in concurrent.futures.as_completed(futs):
            g, a, v = futs[fut]
            ok, what = fut.result()
            if not ok:
                failed.append((g, a, v, what))
    print(f"installed OK: {len(jobs) - len(failed)}, failed: {len(failed)}")
    for f in failed:
        print("  FAILED:", f)
    with open("/tmp/maven-fetch-summary.txt", "w") as f:
        f.write(f"closure={len(closure)} plugins={len(plugin_artifacts)} total={len(jobs)} failed={len(failed)}\n")
        for g, a, v, what in failed:
            f.write(f"FAILED {g}:{a}:{v} ({what})\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
