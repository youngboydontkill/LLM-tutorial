"""W17 · 在本机回环地址启动一次微型 HTTP 服务，完成两次请求后自动退出。"""
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
import json

from library_agent import respond


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/ask":
            return self.reply(404, {"error": "path"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 4096:
                raise ValueError("size")
            body = json.loads(self.rfile.read(size))
            if not isinstance(body, dict) or set(body) != {"query"}:
                raise ValueError("schema")
            query = body["query"]
            if not isinstance(query, str) or not query.strip():
                raise ValueError("query")
        except (TypeError, ValueError, RecursionError):
            return self.reply(400, {"error": "expected one nonempty query"})
        self.reply(200, respond(query))

    def log_message(self, *args):
        pass  # 演示不在日志中打印用户问题


def demo():
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            for body, expected in [({"query": "总馆周日开门吗"}, 200), ({"query": 123}, 400)]:
                conn = HTTPConnection("127.0.0.1", server.server_port, timeout=5)
                try:
                    conn.request("POST", "/ask", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
                    response = conn.getresponse()
                    data = json.loads(response.read())
                    print(response.status, json.dumps(data, ensure_ascii=False))
                    assert response.status == expected
                    if expected == 200:
                        assert data["source"] == "C-NEW"
                finally:
                    conn.close()
        finally:
            server.shutdown()
            worker.join()


if __name__ == "__main__":
    demo()
