import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer
from .store import Store
store = Store(os.environ.get("DB_PATH", "team_tasks.db"))
TOKEN = os.environ.get("API_TOKEN", "")
class Handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def _auth(self):
        return not TOKEN or self.headers.get("Authorization") == f"Bearer {TOKEN}"
    def do_GET(self):
        if self.path == "/health": return self._send(200, {"status": "ok"})
        if not self._auth(): return self._send(401, {"error": "unauthorized"})
        if self.path == "/tasks": return self._send(200, store.list_tasks())
        if self.path == "/milestones": return self._send(200, store.list_milestones())
        return self._send(404, {"error": "not found"})
    def do_POST(self):
        if not self._auth(): return self._send(401, {"error": "unauthorized"})
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        if self.path == "/tasks": return self._send(201, store.add_task(data["title"], data["assignee"]))
        if self.path == "/milestones": return self._send(201, store.add_milestone(data["kind"], data["title"], data["due"]))
        if self.path.startswith("/tasks/") and self.path.endswith("/progress"):
            task = store.update_progress(int(self.path.split("/")[2]), data["progress"])
            return self._send(200 if task else 404, task or {"error": "not found"})
        return self._send(404, {"error": "not found"})
    def log_message(self, *args): pass
if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", "8000"))), Handler).serve_forever()
