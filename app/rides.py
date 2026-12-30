import sqlite3, threading, time
class Rides:
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path, check_same_thread=False); self.db.row_factory = sqlite3.Row; self.lock = threading.Lock()
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS drivers(id INTEGER PRIMARY KEY, name TEXT, vehicle_type TEXT, vehicle TEXT, plate TEXT,
          trust_score INTEGER DEFAULT 0, trips INTEGER DEFAULT 0, verified INTEGER DEFAULT 0, lat REAL, lng REAL);
        CREATE TABLE IF NOT EXISTS rides(id INTEGER PRIMARY KEY, rider_id INTEGER, driver_id INTEGER, origin TEXT, destination TEXT,
          vehicle_type TEXT, status TEXT DEFAULT 'requested', created_at REAL, lat REAL, lng REAL);
        """)
    def _one(self,q,p=()):
        r=self.db.execute(q,p).fetchone(); return dict(r) if r else None
    def add_driver(self,name,vehicle_type,vehicle,plate,trust_score=0,trips=0,verified=False):
        with self.lock:
            c=self.db.execute("INSERT INTO drivers(name,vehicle_type,vehicle,plate,trust_score,trips,verified) VALUES(?,?,?,?,?,?,?)",
                (name,vehicle_type,vehicle,plate,trust_score,trips,1 if verified else 0)); self.db.commit()
        return self.driver_card(c.lastrowid)
    def driver_card(self,driver_id,include_sealed=False):
        """Minimal card before ride. Key data (plate) stays sealed until a verified dispute."""
        cols = "id,name,vehicle_type,vehicle,trust_score,trips,verified" + (",plate" if include_sealed else "")
        return self._one(f"SELECT {cols} FROM drivers WHERE id=?",(driver_id,))
    def request_ride(self,rider_id,origin,destination,vehicle_type):
        if vehicle_type not in ("moto","carro"): vehicle_type="moto"
        with self.lock:
            c=self.db.execute("INSERT INTO rides(rider_id,origin,destination,vehicle_type,created_at) VALUES(?,?,?,?,?)",
                (rider_id,origin,destination,vehicle_type,time.time())); self.db.commit()
        return self._one("SELECT * FROM rides WHERE id=?",(c.lastrowid,))
    def accept_ride(self,ride_id,driver_id):
        with self.lock:
            self.db.execute("UPDATE rides SET driver_id=?,status='accepted' WHERE id=? AND status='requested'",(driver_id,ride_id)); self.db.commit()
        ride=self._one("SELECT * FROM rides WHERE id=?",(ride_id,)); ride["driver"]=self.driver_card(driver_id); return ride
    def update_location(self,ride_id,lat,lng):
        with self.lock:
            self.db.execute("UPDATE rides SET lat=?,lng=?,status='in_progress' WHERE id=?",(lat,lng,ride_id)); self.db.commit()
        return self._one("SELECT * FROM rides WHERE id=?",(ride_id,))
    def complete_ride(self,ride_id):
        with self.lock:
            cur=self.db.execute("UPDATE rides SET status='completed' WHERE id=? AND status IN ('accepted','in_progress')",(ride_id,))
            if cur.rowcount != 1:
                self.db.rollback()
                return {"error": "ride not completable"}
            ride=self._one("SELECT * FROM rides WHERE id=?",(ride_id,))
            if ride and ride["driver_id"]:
                self.db.execute("UPDATE drivers SET trips=trips+1 WHERE id=?",(ride["driver_id"],))
            self.db.commit()
        return self._one("SELECT * FROM rides WHERE id=?",(ride_id,))


    def report_dispute(self, ride_id, reason):
        """Client reports non-compliance. Nothing is exposed yet."""
        with self.lock:
            self.db.execute("UPDATE rides SET status='disputed' WHERE id=?", (ride_id,)); self.db.commit()
        return {"ride_id": ride_id, "status": "disputed", "reason": reason,
                "next": "Favores verifies evidence before revealing any driver key data"}
    def reveal_driver_after_verification(self, ride_id, verified_by_admin=False):
        """Only after Favores verifies the dispute are key data shown to the client."""
        ride = self._one("SELECT * FROM rides WHERE id=?", (ride_id,))
        if not ride or ride["status"] != "disputed":
            return {"error": "no dispute on this ride"}
        if not verified_by_admin:
            return {"status": "under_review", "message": "Data stays sealed until Favores verifies"}
        return {"status": "verified", "driver": self.driver_card(ride["driver_id"], include_sealed=True)}
