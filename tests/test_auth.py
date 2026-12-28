import unittest
from app.auth import Auth
class TestAuth(unittest.TestCase):
    def test_register_login(self):
        a = Auth(); u = a.register("a@b.com", "Ana", "worker", "password123")
        self.assertEqual(u["email"], "a@b.com")
        self.assertEqual(a.register("a@b.com", "Ana", "worker", "password123")["error"], "email already registered")
        s = a.login("a@b.com", "password123"); self.assertIn("token", s)
        self.assertEqual(a.whoami(s["token"])["name"], "Ana")
        self.assertEqual(a.login("a@b.com", "wrong")["error"], "invalid credentials")
if __name__ == "__main__": unittest.main()
