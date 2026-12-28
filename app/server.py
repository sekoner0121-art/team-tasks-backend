import json, os, hmac
from http.server import BaseHTTPRequestHandler, HTTPServer
from .store import Store
from .marketplace import Marketplace
market = Marketplace(os.environ.get("MARKET_DB", ":memory:"))
from .auth import Auth
auth = Auth(os.environ.get("AUTH_DB", ":memory:"))
from .rides import Rides
rides = Rides(os.environ.get("RIDES_DB", ":memory:"))
store = Store(os.environ.get("DB_PATH", "team_tasks.db"))
TOKEN = os.environ.get("API_TOKEN", "")
class Handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def _auth(self):
        return not TOKEN or hmac.compare_digest(self.headers.get("Authorization",""), f"Bearer {TOKEN}")
    def do_GET(self):
        try: return self._get()
        except (ValueError, IndexError): return self._send(400, {"error": "invalid request"})
    def _get(self):
        if self.path == "/health": return self._send(200, {"status": "ok"})
        if not self._auth(): return self._send(401, {"error": "unauthorized"})
        if self.path == "/tasks": return self._send(200, store.list_tasks())
        if self.path == "/milestones": return self._send(200, store.list_milestones())
        if self.path == "/jobs": return self._send(200, market.list_jobs())
        if self.path.startswith("/wallet/"): return self._send(200, market.wallet(int(self.path.split("/")[2])))
        return self._send(404, {"error": "not found"})
    def do_POST(self):
        try: return self._post()
        except (KeyError, ValueError, IndexError, TypeError): return self._send(400, {"error": "missing or invalid field"})
    def _post(self):
        if self.path not in ("/auth/register", "/auth/login") and not self._auth(): return self._send(401, {"error": "unauthorized"})
        try: data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except Exception: return self._send(400, {"error": "invalid json"})
        if self.path == "/tasks": return self._send(201, store.add_task(data["title"], data["assignee"]))
        if self.path == "/milestones": return self._send(201, store.add_milestone(data["kind"], data["title"], data["due"]))
        if self.path == "/rides": return self._send(201, rides.request_ride(data["rider_id"], data["origin"], data["destination"], data.get("vehicle_type","moto")))
        if self.path.startswith("/rides/"):
            parts=self.path.split("/"); ride_id=int(parts[2]); action=parts[3]
            if action=="accept": return self._send(200, rides.accept_ride(ride_id, data["driver_id"]))
            if action=="location": return self._send(200, rides.update_location(ride_id, data["lat"], data["lng"]))
            if action=="complete": return self._send(200, rides.complete_ride(ride_id))
        if self.path == "/auth/register": return self._send(201, auth.register(data["email"], data["name"], data["role"], data["password"]))
        if self.path == "/auth/login": return self._send(200, auth.login(data["email"], data["password"]))
        if self.path == "/users": return self._send(201, market.add_user(data["name"], data["role"]))
        if self.path == "/jobs": return self._send(201, market.post_job(data["title"], data.get("description",""), data["budget"], data["client_id"], data.get("payment_mode","escrow")))
        if self.path.startswith("/jobs/"):
            parts = self.path.split("/"); job_id = int(parts[2]); action = parts[3]
            if action == "accept": return self._send(200, market.accept_job(job_id, data["worker_id"]))
            if action == "progress": return self._send(200, market.set_progress(job_id, data["progress"]))
            if action == "complete": return self._send(200, market.complete_job(job_id))
            if action == "rate": return self._send(200, market.rate(data["user_id"], data["stars"]))
        if self.path.startswith("/tasks/") and self.path.endswith("/progress"):
            task = store.update_progress(int(self.path.split("/")[2]), data["progress"])
            return self._send(200 if task else 404, task or {"error": "not found"})
        return self._send(404, {"error": "not found"})
    def log_message(self, *args): pass
if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", "8000"))), Handler).serve_forever()
