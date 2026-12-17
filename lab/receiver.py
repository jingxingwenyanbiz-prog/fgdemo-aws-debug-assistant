"""Display only validated synthetic events."""
import argparse
from datetime import datetime
import ipaddress
import socket
from http.server import BaseHTTPRequestHandler, HTTPServer

BODY = b'{"event":"FALCON_GUARDIAN_TEST_ONLY","synthetic":true}'


class LocalServer(HTTPServer):
    allow_reuse_address = False

    def server_bind(self):
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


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
                or "Content-Encoding" in self.headers):
            return self.reply(400)
        received = self.rfile.read(len(BODY))
        if received != BODY:
            return self.reply(400)
        stamp = datetime.now().astimezone().isoformat(timespec="seconds")
        print(f"[{stamp}] {self.client_address[0]} POST /telemetry "
              f"{received.decode('ascii')}", flush=True)
        self.reply(204)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--bind", type=ipaddress.IPv4Address, default="127.0.0.1")
    addr = parser.parse_args().bind
    if not any(addr in ipaddress.ip_network(net) for net in
               ("127.0.0.0/8", "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")):
        parser.error("受信端末のループバックまたはプライベート IPv4 を指定してください。")
    with LocalServer((str(addr), 8765), Handler) as server:
        print(f"待受中 http://{addr}:8765/  (Ctrl+C で終了)", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
