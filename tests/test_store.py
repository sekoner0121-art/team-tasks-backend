import unittest
from app.store import Store
class TestStore(unittest.TestCase):
    def test_task_progress(self):
        s = Store(); t = s.add_task("Setup", "Hugo")
        self.assertEqual(s.update_progress(t["id"], 70)["status"], "in_progress")
        self.assertEqual(s.update_progress(t["id"], 100)["status"], "done")
    def test_milestone(self):
        s = Store(); m = s.add_milestone("payment", "First payment", "2026-12-28")
        self.assertEqual(s.list_milestones()[0]["id"], m["id"])
if __name__ == "__main__": unittest.main()
