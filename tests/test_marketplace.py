import unittest
from app.marketplace import Marketplace
class TestMarketplace(unittest.TestCase):
    def test_full_flow(self):
        m = Marketplace(); client = m.add_user("Cliente", "client"); worker = m.add_user("Trabajador", "worker")
        job = m.post_job("Diseno de logo", "Logo simple", 1000, client["id"])
        self.assertEqual(job["escrow"], 1000)
        m.accept_job(job["id"], worker["id"]); m.set_progress(job["id"], 70)
        done = m.complete_job(job["id"])
        self.assertEqual(done["payout"], 900); self.assertEqual(done["commission"], 100)
        self.assertEqual(m.wallet(worker["id"])["balance"], 900)
        self.assertEqual(m.rate(worker["id"], 5)["rating"], 5)
if __name__ == "__main__": unittest.main()
