"""Tiny web server for Railway: serves the pages in public/.

Optional password: set SITE_USER and SITE_PASSWORD in Railway's Variables tab and
the site asks for them before showing anything. Leave them unset for no password.
Railway provides PORT automatically.
"""
import base64
import hmac
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
USER = os.environ.get("SITE_USER", "")
PASSWORD = os.environ.get("SITE_PASSWORD", "")


class Handler(SimpleHTTPRequestHandler):
    def _authorized(self):
        if not PASSWORD:
            return True
        header = self.headers.get("Authorization", "")
        if not header.startswith("Basic "):
            return False
        try:
            user, _, pw = base64.b64decode(header[6:]).decode().partition(":")
        except Exception:
            return False
        return hmac.compare_digest(user, USER) and hmac.compare_digest(pw, PASSWORD)

    def do_GET(self):
        if self.path in ("/health", "/healthz"):
            self.send_response(200); self.end_headers(); self.wfile.write(b"ok"); return
        if not self._authorized():
            self.send_response(401)
            self.send_header("WWW-Authenticate", 'Basic realm="PauliePopulation"')
            self.end_headers()
            return
        if self.path in ("/", "/index.html") and not os.path.exists(os.path.join(ROOT, "index.html")):
            body = (b"<!DOCTYPE html><meta charset=utf-8><title>PauliePopulation</title>"
                    b"<body style='font:16px system-ui;max-width:640px;margin:60px auto'>"
                    b"<h1>PauliePopulation</h1><p>The analysis pages haven't been added to this deployment yet. "
                    b"Build them with <code>pipeline/run_all.sh</code> and place them in <code>public/</code>.</p>")
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return
        super().do_GET()

    def do_HEAD(self):
        self.do_GET()

    def end_headers(self):
        self.send_header("X-Robots-Tag", "noindex")  # keep it out of search engines
        super().end_headers()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print(f"serving {ROOT} on port {port}; password {'on' if PASSWORD else 'off'}")
    ThreadingHTTPServer(("0.0.0.0", port), partial(Handler, directory=ROOT)).serve_forever()
