import sqlite3, threading
COMMISSION = 0.10
class Marketplace:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path, check_same_thread=False); self.db.row_factory = sqlite3.Row; self.lock = threading.Lock()
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT, role TEXT, balance REAL DEFAULT 0, rating REAL DEFAULT 0, ratings INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY, title TEXT, description TEXT, budget REAL, client_id INTEGER, worker_id INTEGER, progress INTEGER DEFAULT 0, status TEXT DEFAULT 'open', escrow REAL DEFAULT 0, payment_mode TEXT DEFAULT 'escrow');
        """)
    def _one(self, q, p=()):
        r = self.db.execute(q, p).fetchone(); return dict(r) if r else None
    def add_user(self, name, role):
        with self.lock:
            c = self.db.execute("INSERT INTO users(name,role) VALUES(?,?)", (name, role)); self.db.commit()
            return self._one("SELECT * FROM users WHERE id=?", (c.lastrowid,))
    def post_job(self, title, description, budget, client_id, payment_mode='escrow'):
        if payment_mode not in ('escrow','cod','advance'): payment_mode='escrow'
        if not title or float(budget) <= 0: return {"error": "invalid job"}
        with self.lock:
            c = self.db.execute("INSERT INTO jobs(title,description,budget,client_id,escrow,payment_mode) VALUES(?,?,?,?,?,?)", (title, description, budget, client_id, budget if payment_mode!="cod" else 0, payment_mode)); self.db.commit()
            return self._one("SELECT * FROM jobs WHERE id=?", (c.lastrowid,))
    def list_jobs(self, status=None):
        q = "SELECT * FROM jobs" + (" WHERE status=?" if status else "") + " ORDER BY id DESC"
        return [dict(r) for r in self.db.execute(q, (status,) if status else ())]
    def accept_job(self, job_id, worker_id):
        with self.lock:
            self.db.execute("UPDATE jobs SET worker_id=?,status='accepted' WHERE id=? AND status='open'", (worker_id, job_id)); self.db.commit()
            return self._one("SELECT * FROM jobs WHERE id=?", (job_id,))
    def set_progress(self, job_id, progress):
        progress = max(0, min(100, int(progress)))
        with self.lock:
            self.db.execute("UPDATE jobs SET progress=?,status='in_progress' WHERE id=? AND status IN ('accepted','in_progress')", (progress, job_id)); self.db.commit()
            return self._one("SELECT * FROM jobs WHERE id=?", (job_id,))
    def complete_job(self, job_id):
        job = self._one("SELECT * FROM jobs WHERE id=?", (job_id,))
        if not job or job["status"] not in ("accepted","in_progress") or not job["worker_id"]: return {"error": "job not completable"}
        payout = round(job["escrow"] * (1 - COMMISSION), 2); fee = round(job["escrow"] - payout, 2)
        with self.lock:
            self.db.execute("UPDATE users SET balance=balance+? WHERE id=?", (payout, job["worker_id"]))
            self.db.execute("UPDATE jobs SET progress=100,status='completed',escrow=0 WHERE id=?", (job_id,)); self.db.commit()
        done = self._one("SELECT * FROM jobs WHERE id=?", (job_id,)); done["payout"] = payout; done["commission"] = fee
        return done
    def rate(self, user_id, stars):
        if not 1 <= int(stars) <= 5: return {"error": "stars must be 1-5"}
        u = self._one("SELECT * FROM users WHERE id=?", (user_id,))
        if not u: return {"error": "user not found"}
        total = u["rating"] * u["ratings"] + stars; n = u["ratings"] + 1
        with self.lock:
            self.db.execute("UPDATE users SET rating=?,ratings=? WHERE id=?", (round(total / n, 2), n, user_id)); self.db.commit()
        return self._one("SELECT * FROM users WHERE id=?", (user_id,))
    def wallet(self, user_id):
        return self._one("SELECT id,name,role,balance,rating,ratings FROM users WHERE id=?", (user_id,))

def trust_score(user, completed_jobs=0, verified=False):
    """0-100 reliability: rating 50, completed jobs 30, verified identity 20."""
    rating_part = (user.get("rating", 0) / 5) * 50 if user.get("ratings") else 25
    jobs_part = min(completed_jobs, 20) / 20 * 30
    verified_part = 20 if verified else 0
    score = round(rating_part + jobs_part + verified_part)
    level = "Alta" if score >= 80 else "Media" if score >= 55 else "Nueva"
    suggested = "cod" if score >= 80 else "escrow" if score >= 55 else "advance"
    return {"score": score, "level": level, "suggested_payment_mode": suggested}
