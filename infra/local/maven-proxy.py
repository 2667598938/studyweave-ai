#!/usr/bin/env python3
"""Local CONNECT forwarder for Maven.

Maven's Wagon HTTP client does not send Proxy-Authorization preemptively;
this VM's egress proxy returns 200 to an unauthenticated CONNECT but then
drops the TLS bytes. curl works because it sends the auth header up front.
This forwarder listens on 127.0.0.1:18080, accepts plain CONNECT from Maven
(no auth), and re-issues it to the egress proxy WITH Proxy-Authorization
taken from the HTTPS_PROXY environment variable, then relays bytes.

No credentials are written to any file: the token is read from the
environment at startup and kept only in this process's memory.
Run: python3 /tmp/maven-proxy.py &
Point Maven at: -Dhttps.proxyHost=127.0.0.1 -Dhttps.proxyPort=18080
(and the http.* equivalents), no proxyUser/proxyPassword.
"""
import base64
import os
import socket
import socketserver
import threading

UPSTREAM = os.environ["HTTPS_PROXY"]  # http://user:token@host:port
rest = UPSTREAM.split("://", 1)[1]
CREDS, HOSTPORT = rest.rsplit("@", 1)
UP_HOST, UP_PORT = HOSTPORT.split(":")
UP_PORT = int(UP_PORT)
AUTH = base64.b64encode(CREDS.encode()).decode()


class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        print("CONN from", self.client_address, flush=True)
        try:
            # Read CONNECT request headers from Maven.
            buf = b""
            while b"\r\n\r\n" not in buf:
                chunk = self.request.recv(4096)
                if not chunk:
                    return
                buf += chunk
            line = buf.split(b"\r\n", 1)[0].decode()
            parts = line.split(" ")
            if len(parts) < 2 or parts[0] != "CONNECT":
                self.request.sendall(b"HTTP/1.1 405 Method Not Allowed\r\n\r\n")
                return
            target = parts[1]
            up = socket.create_connection((UP_HOST, UP_PORT), timeout=30)
            up.sendall(
                f"CONNECT {target} HTTP/1.1\r\n"
                f"Host: {target}\r\n"
                f"Proxy-Authorization: Basic {AUTH}\r\n\r\n".encode()
            )
            resp = b""
            while b"\r\n\r\n" not in resp:
                chunk = up.recv(4096)
                if not chunk:
                    up.close()
                    return
                resp += chunk
            if b"200" not in resp.split(b"\r\n", 1)[0]:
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
            t1.start()
            t2.start()
            t1.join()
            t2.join()
            up.close()
        except OSError:
            return


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    with Server(("127.0.0.1", 18080), Handler) as srv:
        print("maven CONNECT forwarder on 127.0.0.1:18080", flush=True)
        srv.serve_forever()
