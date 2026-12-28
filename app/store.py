import sqlite3, threading
class Store:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.lock = threading.Lock()
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, title TEXT, assignee TEXT, progress INTEGER DEFAULT 0, status TEXT DEFAULT 'pending');
        CREATE TABLE IF NOT EXISTS milestones(id INTEGER PRIMARY KEY, kind TEXT, title TEXT, due TEXT, done INTEGER DEFAULT 0);
        """)
    def add_task(self, title, assignee):
        with self.lock:
            cur = self.db.execute("INSERT INTO tasks(title,assignee) VALUES(?,?)", (title, assignee)); self.db.commit()
            return dict(self.db.execute("SELECT * FROM tasks WHERE id=?", (cur.lastrowid,)).fetchone())
    def list_tasks(self):
        return [dict(r) for r in self.db.execute("SELECT * FROM tasks ORDER BY id")]
    def update_progress(self, task_id, progress):
        progress = max(0, min(100, int(progress)))
        status = "done" if progress == 100 else "in_progress" if progress > 0 else "pending"
        with self.lock:
            self.db.execute("UPDATE tasks SET progress=?,status=? WHERE id=?", (progress, status, task_id)); self.db.commit()
            row = self.db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
            return dict(row) if row else None
    def add_milestone(self, kind, title, due):
        with self.lock:
            cur = self.db.execute("INSERT INTO milestones(kind,title,due) VALUES(?,?,?)", (kind, title, due)); self.db.commit()
            return dict(self.db.execute("SELECT * FROM milestones WHERE id=?", (cur.lastrowid,)).fetchone())
    def list_milestones(self):
        return [dict(r) for r in self.db.execute("SELECT * FROM milestones ORDER BY due")]
