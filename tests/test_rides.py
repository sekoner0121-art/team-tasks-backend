import unittest
from app.rides import Rides
class TestRides(unittest.TestCase):
    def test_ride_flow_and_driver_card(self):
        r=Rides(); d=r.add_driver("Conductor Demo","moto","Italika FT150","ABC-123",92,140,True)
        self.assertEqual(d["plate"],"ABC-123"); self.assertNotIn("phone",d)
        ride=r.request_ride(1,"Centro","Altaria","moto")
        accepted=r.accept_ride(ride["id"],d["id"]); self.assertEqual(accepted["driver"]["trust_score"],92)
        r.update_location(ride["id"],21.88,-102.29)
        self.assertEqual(r.complete_ride(ride["id"])["status"],"completed")
if __name__=="__main__": unittest.main()
