"""Loopback-only demo. Never log request data."""
from http.server import BaseHTTPRequestHandler, HTTPServer

BODY = b'{"event":"FALCON_GUARDIAN_TEST_ONLY","synthetic":true}'


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(3)

    def log_message(self, *args):
        pass

    def reply(self, status, data=b""):
        self.send_response(status)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.reply(200, b"Falcon Guardian Test Server\n")
        else:
            self.reply(404)

    def do_POST(self):
        if self.path != "/telemetry":
            return self.reply(404)
        if (self.headers.get_all("Content-Length") != [str(len(BODY))]
                or self.headers.get_all("Content-Type") != ["application/json"]
                or "Transfer-Encoding" in self.headers
                or self.rfile.read(len(BODY)) != BODY):
            return self.reply(400)
        print("固定データを1件受信しました。", flush=True)
        self.reply(204)


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", 8765), Handler) as server:
        print("待受中 http://127.0.0.1:8765/  (Ctrl+C で終了)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
