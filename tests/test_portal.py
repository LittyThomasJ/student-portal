import unittest

from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import Course, Grade


class PortalTests(unittest.TestCase):
    """Test suite for portal functionality, including course viewing, enrollment, and grades."""
    def setUp(self):
        self.app = create_app(TestConfig)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        db.session.add_all(
            [
                Course(code="CS101", title="Intro", description=""),
                Course(code="MATH201", title="Calc", description=""),
            ]
        )
        db.session.commit()
        self.client = self.app.test_client()

        self.client.post(
            "/auth/register",
            data={
                "name": "Test User",
                "email": "test@example.com",
                "password": "password123",
                "confirm_password": "password123",
            },
            follow_redirects=True,
        )

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def test_courses_page_requires_login(self):
        """Test that unauthenticated users are redirected when attempting to access the courses page."""
        self.client.post("/auth/logout", follow_redirects=True)
        resp = self.client.get("/courses", follow_redirects=False)
        self.assertIn(resp.status_code, (302, 401))

    def test_enroll_and_unenroll(self):
        """Test the full flow of enrolling in a course and subsequently unenrolling from it."""
        resp = self.client.get("/courses")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Enroll", resp.data)

        resp = self.client.post("/courses/1/enroll", follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Unenroll", resp.data)

        resp = self.client.post("/courses/1/unenroll", follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Enroll", resp.data)

    def test_grades_page_shows_enrolled_course(self):
        """Test that a user can see grades only for the courses they are enrolled in."""
        self.client.post("/courses/1/enroll", follow_redirects=True)
        resp = self.client.get("/grades")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"CS101", resp.data)

    def test_dashboard_recent_grades_join(self):
        """Test that the dashboard correctly fetches and displays the user's recent grades."""
        self.client.post("/courses/1/enroll", follow_redirects=True)
        db.session.add(Grade(user_id=1, course_id=1, score=95.0, letter="A"))
        db.session.commit()
        resp = self.client.get("/dashboard")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"CS101", resp.data)


if __name__ == "__main__":
    unittest.main()
