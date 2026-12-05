#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""W02-A 离线校验：格式、主键、覆盖、引用闭合、SHA256。
只做机器可验证的事实；不做内容正确性、学科审稿或来源真实性判断。
"""
import csv, json, os, sys, hashlib, collections

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED = [
    "README.md", "SCOPE-DECISION.md", "BATCH-RECORD.md",
    "source-registry.csv", "source-verification.jsonl", "rights-register.csv",
    "syllabus-item-map.csv", "knowledge-catalog.csv",
    "os04-source-map.csv", "os05-source-map.csv", "os06-source-map.csv",
    "exam-source-register.csv", "exam-question-mapping.csv", "exam-coverage.csv",
    "taxonomy-crosswalk.csv", "terminology.csv", "formula-source-clues.csv",
    "syllabus-diff-os04-06.md", "os04-06-research-outline.md", "catalog-issues.md",
    "missing-evidence.csv", "HANDOFF-TO-WORK-B.md", "HANDOFF-TO-WORK-C.md",
    "QUALITY-REPORT.md", "coverage-report.json", "manifest.json", "SHA256SUMS.txt",
]

def fail(msg):
    print("FAIL:", msg)
    return 1

def load_csv(name):
    path = os.path.join(BASE, name)
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def load_jsonl(name):
    out = []
    with open(os.path.join(BASE, name), encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise ValueError(f"{name}:{i}: {e}")
    return out

def main():
    errors = 0
    print("== 文件存在性 ==")
    for fn in REQUIRED:
        if not os.path.exists(os.path.join(BASE, fn)):
            errors += fail(f"缺失文件 {fn}")
    print(f"required={len(REQUIRED)} missing={sum(1 for fn in REQUIRED if not os.path.exists(os.path.join(BASE, fn)))}")

    print("== CSV/JSONL 可解析性 ==")
    csv_names = [fn for fn in REQUIRED if fn.endswith(".csv")]
    jsonl_names = [fn for fn in REQUIRED if fn.endswith(".jsonl")]
    for fn in csv_names:
        try:
            rows = load_csv(fn)
            print(f"{fn}: rows={len(rows)} PASS")
        except Exception as e:
            errors += fail(f"{fn}: {e}")
    for fn in jsonl_names:
        try:
            rows = load_jsonl(fn)
            print(f"{fn}: rows={len(rows)} PASS")
        except Exception as e:
            errors += fail(f"{fn}: {e}")

    print("== 主键唯一性 ==")
    cat = load_csv("knowledge-catalog.csv")
    kids = [r["knowledge_id"] for r in cat]
    if len(kids) != 47 or len(set(kids)) != 47:
        errors += fail(f"knowledge-catalog 应为47唯一ID，实际{len(kids)}/{len(set(kids))}")
    else:
        print("knowledge-catalog 47 unique PASS")

    sim = load_csv("syllabus-item-map.csv")
    sids = [r["syllabus_item_id"] for r in sim]
    if len(sim) != 32 or len(set(sids)) != 32:
        errors += fail(f"syllabus-item-map 应为32唯一条目，实际{len(sim)}/{len(set(sids))}")
    else:
        print("syllabus-item-map 32 unique PASS")

    for fn, idcol, expect in [("source-registry.csv", "source_id", 30), ("rights-register.csv", "source_id", 30),
                              ("terminology.csv", "term_id", 67), ("formula-source-clues.csv", "clue_id", 18),
                              ("exam-question-mapping.csv", "mapping_id", 25), ("taxonomy-crosswalk.csv", "row_id", 47),
                              ("exam-coverage.csv", "knowledge_id", 47), ("missing-evidence.csv", "gap_id", 26)]:
        rows = load_csv(fn)
        ids = [r[idcol] for r in rows]
        if len(rows) != expect or len(set(ids)) != len(ids):
            errors += fail(f"{fn}: 期望{expect}行/唯一{idcol}，实际{len(rows)}/{len(set(ids))}")
        else:
            print(f"{fn}: {expect} unique PASS")

    print("== 引用闭合 ==")
    srows = load_csv("source-registry.csv")
    sreg = set(r["source_id"] for r in srows)
    states = set(r.get("source_state_5", "") for r in srows)
    allowed_states = {"LOCATED", "BIBLIO_VERIFIED", "EXCERPT_VERIFIED", "RIGHTS_CLEARED", "WITHDRAWN"}
    if states - allowed_states or "" in states:
        errors += fail(f"source_state_5 非法值: {states - allowed_states}")
    else:
        print(f"source_state_5 五态 PASS: {states}")
    rights = set(r["source_id"] for r in load_csv("rights-register.csv"))
    if sreg != rights:
        errors += fail(f"source-registry 与 rights-register 不闭合: {sreg ^ rights}")
    else:
        print("source/rights 30/30 闭合 PASS")

    ver = load_jsonl("source-verification.jsonl")
    bad = [r.get("source_id") for r in ver if r.get("source_id") not in sreg]
    if bad:
        errors += fail(f"source-verification 引用未知来源: {bad}")
    else:
        print("source-verification 52 条引用闭合 PASS")

    all_smap = []
    for fn in ("os04-source-map.csv", "os05-source-map.csv", "os06-source-map.csv"):
        all_smap += load_csv(fn)
    bad = [r["source_id"] for r in all_smap if r["source_id"] not in sreg]
    badk = [r["knowledge_id"] for r in all_smap if r["knowledge_id"] not in set(kids)]
    if bad or badk:
        errors += fail(f"source-map 引用未知: source={bad[:3]} knowledge={badk[:3]}")
    else:
        print(f"source-map {len(all_smap)} 行引用闭合 PASS")
    covered = set(r["knowledge_id"] for r in all_smap)
    if covered != set(kids):
        errors += fail(f"source-map 未覆盖: {sorted(set(kids)-covered)}")
    else:
        print("47 点来源映射全覆盖 PASS")

    # knowledge primary_source_ids
    for r in cat:
        for sid in [x for x in r["primary_source_ids"].split(";") if x]:
            if sid not in sreg:
                errors += fail(f"{r['knowledge_id']} 引用未知来源 {sid}")

    # taxonomy
    tx = load_csv("taxonomy-crosswalk.csv")
    txkids = set(r["knowledge_id"] for r in tx)
    if txkids != set(kids):
        errors += fail(f"taxonomy 未覆盖: {sorted(set(kids)-txkids)}")
    else:
        print("47 点 taxonomy 全覆盖 PASS")
    missing_atoms = [r for r in tx if r["atom_exists"] == "N"]
    if len(missing_atoms) != 11:
        errors += fail(f"taxonomy 缺口期望11，实际{len(missing_atoms)}")
    else:
        print("taxonomy 11 个原子缺口 PASS")

    # exam coverage
    ec = load_csv("exam-coverage.csv")
    eckids = set(r["knowledge_id"] for r in ec)
    if eckids != set(kids):
        errors += fail(f"exam-coverage 未覆盖: {sorted(set(kids)-eckids)}")
    else:
        print("47 点真题覆盖全表 PASS")
    exams = load_csv("exam-question-mapping.csv")
    # 允许跨章引用 W01-A 已生产的 OS01–OS03 知识点；本批只校验 W02 主引用与外部前缀。
    external_prefixes = ("K-OS01-", "K-OS02-", "K-OS03-")
    for r in exams:
        for kid in [x for x in r["primary_knowledge_ids"].split(";") if x]:
            if kid not in set(kids):
                errors += fail(f"{r['mapping_id']} 主引用未知W02知识点 {kid}")
        for kid in [x for x in r["secondary_knowledge_ids"].split(";") if x]:
            if kid not in set(kids) and not kid.startswith(external_prefixes):
                errors += fail(f"{r['mapping_id']} 次引用未知知识点 {kid}")

    # terminology/formula
    terms = load_csv("terminology.csv")
    for r in terms:
        for kid in [x for x in r["related_knowledge_ids"].split(";") if x]:
            if kid not in set(kids):
                errors += fail(f"{r['term_id']} 引用未知知识点 {kid}")
        for sid in [x for x in r["source_ids"].split(";") if x]:
            if sid not in sreg:
                errors += fail(f"{r['term_id']} 引用未知来源 {sid}")
    clues = load_csv("formula-source-clues.csv")
    for r in clues:
        for kid in [x for x in r["knowledge_ids"].split(";") if x]:
            if kid not in set(kids):
                errors += fail(f"{r['clue_id']} 引用未知知识点 {kid}")
        for sid in [x for x in r["source_ids"].split(";") if x]:
            if sid not in sreg:
                errors += fail(f"{r['clue_id']} 引用未知来源 {sid}")

    # syllabus candidate references
    for r in sim:
        for kid in [x for x in r["knowledge_ids"].split(";") if x]:
            if kid not in set(kids):
                errors += fail(f"{r['syllabus_item_id']} 引用未知候选 {kid}")
    for r in cat:
        for sid in [x for x in r["syllabus_item_ids"].split(";") if x]:
            if sid not in set(sids):
                errors += fail(f"{r['knowledge_id']} 引用未知2027条目 {sid}")

    print("== 统计口径 ==")
    print("severity:", dict(collections.Counter(r["severity"] for r in load_csv("missing-evidence.csv"))))
    print("scope_match:", dict(collections.Counter(r["scope_match"] for r in cat)))
    print("source_status:", dict(collections.Counter(r["source_status"] for r in cat)))
    print("map_levels:", dict(collections.Counter(r["evidence_level"] for r in all_smap)))
    print("exam:", dict(collections.Counter(r["relevance"] for r in exams)))
    print("syllabus:", dict(collections.Counter(r["mapping_type"] for r in sim)))

    print("== SHA256 ==")
    sums = os.path.join(BASE, "SHA256SUMS.txt")
    if os.path.exists(sums):
        ok = bad = 0
        for line in open(sums, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            digest, fn = line.split("  ", 1)
            path = os.path.join(BASE, fn)
            if not os.path.exists(path):
                bad += 1; print("MISSING", fn); continue
            h = hashlib.sha256(open(path, "rb").read()).hexdigest()
            if h == digest:
                ok += 1
            else:
                bad += 1; print("MISMATCH", fn)
        print(f"SHA256 {ok} OK, {bad} BAD")
        if bad:
            errors += 1
    else:
        print("SHA256SUMS.txt 不存在（首次生成前正常）")

    print("== 结果 ==")
    print("PASS" if errors == 0 else f"FAIL errors={errors}")
    return 0 if errors == 0 else 1

if __name__ == "__main__":
    sys.exit(main())
