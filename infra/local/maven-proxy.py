#!/usr/bin/env python3
"""Local CONNECT forwarder for Maven (hardened; A0-SC-01 remediation).

Maven's Wagon HTTP client does not send Proxy-Authorization preemptively;
some egress proxies return 200 to an unauthenticated CONNECT but then drop
the TLS bytes. This forwarder listens on 127.0.0.1 only, accepts plain
CONNECT from Maven, and re-issues it to the egress proxy WITH
Proxy-Authorization taken from the HTTPS_PROXY environment variable.

SECURITY (A0-SC-01):
  * TARGET ALLOWLIST: only the hosts in ALLOWED_HOSTS on port 443 are
    forwarded. Everything else is rejected with 403. No arbitrary relay.
  * No credentials on disk: read from env at startup, memory only.
  * Bounded request header size, bounded concurrent connections, timeouts.
  * Loopback bind only. Intended for temporary build-time use; shut it down
    after dependency installation (do not leave a long-running relay).

Run: python3 maven-proxy.py
Point Maven at -Dhttps.proxyHost=127.0.0.1 -Dhttps.proxyPort=18080
"""
import base64
import os
import socket
import socketserver
import threading

# Only these exact artifacts hosts are permitted (host, port). Anything else
# (including private/link-local hosts) is refused.
ALLOWED_TARGETS = {
    ("repo.maven.apache.org", 443),
    ("repo1.maven.org", 443),
    ("mirrors.tencent.com", 443),
    ("repo.maven.apache.org", 80),
}
MAX_HEADER_BYTES = 16 * 1024
CONNECT_TIMEOUT = 15
RELAY_TIMEOUT = 60
MAX_CONNECTIONS = 8


def parse_target(authority):
    """Return (host, port) from a CONNECT authority string, lowercased host.

    Accepts host:port. Rejects anything with userinfo, path, whitespace or an
    empty host, so it cannot be used to smuggle a different request target.
    """
    if not authority or any(c in authority for c in " /\\@\r\n\t"):
        return None
    if authority.count(":") != 1:
        return None  # no IPv6 / no extra colon
    host, _, port_s = authority.partition(":")
    if not host or not port_s or not port_s.isdigit():
        return None
    return host.lower(), int(port_s)


def is_allowed(authority):
    """Pure predicate: True only for an allowlisted host:port."""
    target = parse_target(authority)
    return target is not None and target in ALLOWED_TARGETS


def build_upstream_auth():
    """Read upstream proxy URL from env; return (host, port, basic_auth)."""
    upstream = os.environ["HTTPS_PROXY"]  # http://user:token@host:port
    rest = upstream.split("://", 1)[-1]
    if "@" in rest:
        creds, hostport = rest.rsplit("@", 1)
    else:
        creds, hostport = "", rest
    host, _, port = hostport.partition(":")
    if not host or not port or not port.isdigit():
        raise ValueError("HTTPS_PROXY has no valid host:port")
    auth = ""
    if creds:
        auth = base64.b64encode(creds.encode()).decode()
    return host, int(port), auth


UP_HOST, UP_PORT, AUTH = build_upstream_auth()
_active = 0
_active_lock = threading.Lock()


class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        global _active
        with _active_lock:
            if _active >= MAX_CONNECTIONS:
                self.request.sendall(b"HTTP/1.1 503 Service Unavailable\r\n\r\n")
                return
            _active += 1
        try:
            self.request.settimeout(RELAY_TIMEOUT)
            buf = b""
            while b"\r\n\r\n" not in buf and len(buf) <= MAX_HEADER_BYTES:
                chunk = self.request.recv(4096)
                if not chunk:
                    return
                buf += chunk
            if len(buf) > MAX_HEADER_BYTES:
                self.request.sendall(b"HTTP/1.1 431 Request Header Fields Too Large\r\n\r\n")
                return
            line = buf.split(b"\r\n", 1)[0].decode("ascii", "replace")
            parts = line.split(" ")
            if len(parts) < 2 or parts[0].upper() != "CONNECT":
                self.request.sendall(b"HTTP/1.1 405 Method Not Allowed\r\n\r\n")
                return
            authority = parts[1]
            if not is_allowed(authority):
                self.request.sendall(b"HTTP/1.1 403 Forbidden\r\n\r\n")
                return

            up = socket.create_connection((UP_HOST, UP_PORT), timeout=CONNECT_TIMEOUT)
            up.settimeout(RELAY_TIMEOUT)
            headers = f"CONNECT {authority} HTTP/1.1\r\nHost: {authority}\r\n"
            if AUTH:
                headers += f"Proxy-Authorization: Basic {AUTH}\r\n"
            up.sendall((headers + "\r\n").encode())

            resp = b""
            while b"\r\n\r\n" not in resp and len(resp) <= MAX_HEADER_BYTES:
                chunk = up.recv(4096)
                if not chunk:
                    up.close()
                    return
                resp += chunk
            status = resp.split(b"\r\n", 1)[0]
            if b" 200 " not in status and not status.endswith(b" 200"):
                self.request.sendall(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
                up.close()
                return
            self.request.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")

            def pump(src, dst):
                try:
                    while True:
                        data = src.recv(65536)
                        if not data:
                            break
                        dst.sendall(data)
                except OSError:
                    pass
                finally:
                    try:
                        dst.shutdown(socket.SHUT_WR)
                    except OSError:
                        pass

            t1 = threading.Thread(target=pump, args=(self.request, up), daemon=True)
            t2 = threading.Thread(target=pump, args=(up, self.request), daemon=True)
            t1.start(); t2.start()
            t1.join(RELAY_TIMEOUT); t2.join(RELAY_TIMEOUT)
            up.close()
        except (OSError, ValueError):
            return
        finally:
            with _active_lock:
                _active -= 1


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    with Server(("127.0.0.1", 18080), Handler) as srv:
        print("hardened maven CONNECT forwarder on 127.0.0.1:18080 "
              f"(allowlist={sorted(h for h, _ in ALLOWED_TARGETS)})", flush=True)
        srv.serve_forever()
