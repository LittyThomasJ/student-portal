import unittest

from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import User


class AuthTests(unittest.TestCase):
    """Test suite for authentication-related functionality, including registration, login, and logout."""
    def setUp(self):
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_register_creates_user_and_logs_in(self):
        """Test that a new user can register successfully and is automatically logged in."""
        resp = self.client.post(
            "/auth/register",
            data={
                "name": "Test User",
                "email": "test@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        user = db.session.execute(db.select(User).where(User.email == "test@example.com")).scalar_one()
        self.assertTrue(user.check_password("password123"))

        dash = self.client.get("/dashboard")
        self.assertEqual(dash.status_code, 200)

    def test_register_duplicate_email_shows_error(self):
        """Test that registering with an already existing email returns an error message."""
        u = User(name="Existing", email="test@example.com")
        u.set_password("password123")
        db.session.add(u)
        db.session.commit()

        resp = self.client.post(
            "/auth/register",
            data={
                "name": "New User",
                "email": "test@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"already registered", resp.data.lower())

    def test_login_success_and_failure(self):
        """Test both successful login with correct credentials and failed login with incorrect credentials."""
        u = User(name="Test User", email="test@example.com")
        u.set_password("password123")
        db.session.add(u)
        db.session.commit()

        bad = self.client.post(
            "/auth/login",
            data={"email": "test@example.com", "password": "wrongpass"},
        )
        self.assertEqual(bad.status_code, 200)
        self.assertIn(b"invalid email or password", bad.data.lower())

        ok = self.client.post(
            "/auth/login",
            data={"email": "test@example.com", "password": "password123"},
            follow_redirects=True,
        )
        self.assertEqual(ok.status_code, 200)
        self.assertIn(b"dashboard", ok.data.lower())

    def test_logout(self):
        """Test that an authenticated user can securely log out of the system."""
        resp = self.client.post(
            "/auth/register",
            data={
                "name": "Test User",
                "email": "test@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)

        out = self.client.post("/auth/logout", follow_redirects=True)
        self.assertEqual(out.status_code, 200)
        self.assertIn(b"sign in", out.data.lower())


if __name__ == "__main__":
    unittest.main()
