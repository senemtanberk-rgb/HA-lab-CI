import unittest
from app import app

class APITest(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
    def test_index(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json["status"], "ok")
        self.assertTrue(r.json["instance"])
    def test_health(self):
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json["status"], "healthy")

if __name__ == "__main__":
    unittest.main()
