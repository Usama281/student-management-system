import tempfile
import unittest
from pathlib import Path

from app import create_app


class StudentManagementTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database = str(Path(self.temp_dir.name) / "test.sqlite3")
        self.app = create_app({
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "DATABASE": database,
        })
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_home_page_shows_empty_state(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"No students yet", response.data)

    def test_add_student_and_display_record(self):
        response = self.client.post("/students", data={
            "student_id": "STU-1001",
            "full_name": "Alex Morgan",
            "email": "alex@example.edu",
            "course": "Computer Science",
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Alex Morgan", response.data)
        self.assertIn(b"STU-1001", response.data)

    def test_duplicate_student_id_is_rejected(self):
        student = {
            "student_id": "STU-1001",
            "full_name": "Alex Morgan",
            "email": "alex@example.edu",
            "course": "Computer Science",
        }
        self.client.post("/students", data=student)
        student["full_name"] = "Jamie Lee"

        response = self.client.post("/students", data=student, follow_redirects=True)

        self.assertIn(b"That student ID is already in use.", response.data)
        self.assertNotIn(b"Jamie Lee", response.data)

    def test_missing_fields_are_rejected(self):
        response = self.client.post(
            "/students", data={"student_id": "STU-1002"}, follow_redirects=True
        )
        self.assertIn(b"Please complete all fields.", response.data)


if __name__ == "__main__":
    unittest.main()
