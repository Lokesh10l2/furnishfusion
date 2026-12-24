import tempfile, unittest
from app import create_app

class FurnishFusionTests(unittest.TestCase):
    def setUp(self):
        self.dbfile = tempfile.NamedTemporaryFile(suffix=".db")
        self.app = create_app({"TESTING":True,"WTF_CSRF_ENABLED":False,"SECRET_KEY":"test","DATABASE":self.dbfile.name})
        self.client = self.app.test_client()
    def tearDown(self): self.dbfile.close()
    def test_homepage(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code,200)
        self.assertIn(b"FurnishFusion",response.data)
    def test_register_login(self):
        response = self.client.post("/register",data={"name":"Test User","email":"test@example.com","password":"securepass123"},follow_redirects=True)
        self.assertEqual(response.status_code,200)
        self.client.post("/logout")
        response = self.client.post("/login",data={"email":"test@example.com","password":"securepass123"},follow_redirects=True)
        self.assertEqual(response.status_code,200)
    def test_add_to_cart(self):
        response = self.client.post("/cart/add/sofa-001",follow_redirects=True)
        self.assertEqual(response.status_code,200)
        self.assertIn(b"Your bag",response.data)
if __name__ == "__main__": unittest.main()
