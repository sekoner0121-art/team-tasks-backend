import unittest
from app.rides import Rides
class TestRides(unittest.TestCase):
    def test_ride_flow_and_driver_card(self):
        r=Rides(); d=r.add_driver("Conductor Demo","moto","Italika FT150","ABC-123",92,140,True)
        # Plate is sealed key data: not on the initial/accepted card.
        self.assertNotIn("plate",d); self.assertNotIn("phone",d)
        ride=r.request_ride(1,"Centro","Altaria","moto")
        accepted=r.accept_ride(ride["id"],d["id"]); self.assertEqual(accepted["driver"]["trust_score"],92)
        self.assertNotIn("plate",accepted["driver"])
        r.update_location(ride["id"],21.88,-102.29)
        self.assertEqual(r.complete_ride(ride["id"])["status"],"completed")
    def test_plate_revealed_only_after_verified_dispute(self):
        r=Rides(); d=r.add_driver("Conductor Demo","moto","Italika FT150","ABC-123",92,140,True)
        ride=r.request_ride(1,"Centro","Altaria","moto"); r.accept_ride(ride["id"],d["id"])
        self.assertIn("error",r.reveal_driver_after_verification(ride["id"],True))
        r.report_dispute(ride["id"],"no llego")
        under=r.reveal_driver_after_verification(ride["id"],False)
        self.assertEqual(under["status"],"under_review"); self.assertNotIn("driver",under)
        verified=r.reveal_driver_after_verification(ride["id"],True)
        self.assertEqual(verified["driver"]["plate"],"ABC-123")
    def test_complete_only_once_and_only_after_accept(self):
        r=Rides(); d=r.add_driver("Conductor Demo","moto","Italika FT150","ABC-123",92,140,True)
        ride=r.request_ride(1,"Centro","Altaria","moto")
        self.assertIn("error",r.complete_ride(ride["id"]))
        r.accept_ride(ride["id"],d["id"])
        self.assertEqual(r.complete_ride(ride["id"])["status"],"completed")
        self.assertIn("error",r.complete_ride(ride["id"]))
        self.assertEqual(r.driver_card(d["id"])["trips"],141)
if __name__=="__main__": unittest.main()
