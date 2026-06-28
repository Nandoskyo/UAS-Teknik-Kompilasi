"""
=============================================================
  Web Server — Compiler Translator Indonesia → Sunda
  Menggunakan http.server bawaan Python (tanpa dependensi)
=============================================================
"""
import sys
import os
import json
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler

# Tambahkan direktori translator ke path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compiler import CompilerTranslator

compiler = CompilerTranslator()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # Suppress default log output

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self._serve_html()
        else:
            self._404()

    def do_POST(self):
        if self.path == "/translate":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            try:
                data = json.loads(body)
                kalimat = data.get("kalimat", "").strip()
                if not kalimat:
                    self._json({"error": "Kalimat kosong."}, 400)
                    return
                hasil = compiler.kompilasi(kalimat)
                self._json(hasil)
            except Exception as e:
                self._json({"error": str(e)}, 500)
        else:
            self._404()

    def _json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _serve_html(self):
        html_path = os.path.join(os.path.dirname(__file__), "index.html")
        with open(html_path, "rb") as f:
            body = f.read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _404(self):
        self.send_response(404)
        self.end_headers()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8787
    server = HTTPServer(("0.0.0.0", port), Handler)
    print(f"Server berjalan di http://localhost:{port}")
    server.serve_forever()
