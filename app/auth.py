import hashlib, hmac, os, secrets, sqlite3, threading
class Auth:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path, check_same_thread=False); self.db.row_factory = sqlite3.Row; self.lock = threading.Lock()
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS accounts(id INTEGER PRIMARY KEY, email TEXT UNIQUE, name TEXT, role TEXT, salt TEXT, pw_hash TEXT);
        CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, account_id INTEGER);
        """)
    def _hash(self, password, salt):
        return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 100_000).hex()
    def register(self, email, name, role, password):
        if len(password) < 8: return {"error": "password too short"}
        if "@" not in email or role not in ("client","worker"): return {"error": "invalid email or role"}
        salt = secrets.token_hex(16)
        try:
            with self.lock:
                c = self.db.execute("INSERT INTO accounts(email,name,role,salt,pw_hash) VALUES(?,?,?,?,?)",
                                    (email.lower(), name, role, salt, self._hash(password, salt))); self.db.commit()
        except sqlite3.IntegrityError:
            return {"error": "email already registered"}
        return {"id": c.lastrowid, "email": email.lower(), "name": name, "role": role}
    def login(self, email, password):
        row = self.db.execute("SELECT * FROM accounts WHERE email=?", (email.lower(),)).fetchone()
        if not row or not hmac.compare_digest(self._hash(password, row["salt"]), row["pw_hash"]):
            return {"error": "invalid credentials"}
        token = secrets.token_urlsafe(32)
        with self.lock:
            self.db.execute("INSERT INTO sessions(token,account_id) VALUES(?,?)", (token, row["id"])); self.db.commit()
        return {"token": token, "id": row["id"], "name": row["name"], "role": row["role"]}
    def whoami(self, token):
        row = self.db.execute("SELECT a.id,a.email,a.name,a.role FROM sessions s JOIN accounts a ON a.id=s.account_id WHERE s.token=?", (token,)).fetchone()
        return dict(row) if row else {"error": "invalid token"}
