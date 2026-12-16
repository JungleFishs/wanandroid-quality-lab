"""小型接口替身，仅监听回环地址，不模拟或宣称覆盖线上全部行为。"""
import json
from contextlib import contextmanager
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock, Thread
from urllib.parse import parse_qs

DEMO_USERNAME = "demo-student"
DEMO_PASSWORD = "offline-demo-only"


@contextmanager
def demo_server():
    entries = {}
    next_id = 0
    lock = Lock()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reply(self, code=0, data=None, *, cookie=None, status=200):
            body = json.dumps({"errorCode": code, "errorMsg": "", "data": data}).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            if cookie:
                self.send_header("Set-Cookie", cookie)
            self.end_headers()
            self.wfile.write(body)

        def authenticated(self):
            try:
                cookie = SimpleCookie(self.headers.get("Cookie", ""))
            except CookieError:
                return False
            return "demo_session" in cookie and cookie["demo_session"].value == "active"

        def do_GET(self):
            if self.path not in ("/user/lg/userinfo/json", "/lg/collect/usertools/json"):
                return self.reply(-1, status=404)
            if not self.authenticated():
                return self.reply(-1001)
            if self.path == "/user/lg/userinfo/json":
                return self.reply(data={"userInfo": {"username": DEMO_USERNAME}})
            with lock:
                items = list(entries.values())
            return self.reply(data=items)

        def do_POST(self):
            nonlocal next_id
            form = parse_qs(
                self.rfile.read(int(self.headers.get("Content-Length", 0))).decode(),
                keep_blank_values=True,
            )

            def field(name):
                return form.get(name, [""])[0]

            if self.path == "/user/login":
                if field("username") != DEMO_USERNAME or field("password") != DEMO_PASSWORD:
                    return self.reply(-1)
                return self.reply(
                    data={"username": DEMO_USERNAME},
                    cookie="demo_session=active; Path=/; HttpOnly",
                )
            if self.path not in ("/lg/collect/addtool/json", "/lg/collect/deletetool/json"):
                return self.reply(-1, status=404)
            if not self.authenticated():
                return self.reply(-1001)
            if self.path == "/lg/collect/addtool/json":
                if not field("name") or not field("link"):
                    return self.reply(-1)
                with lock:
                    next_id += 1
                    item = {"id": next_id, "name": field("name"), "link": field("link")}
                    entries[next_id] = item
                return self.reply(data=item)
            entry_id = field("id")
            with lock:
                removed = entries.pop(int(entry_id), None) if entry_id.isdecimal() else None
            return self.reply(0 if removed else -1)

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            worker.join()
