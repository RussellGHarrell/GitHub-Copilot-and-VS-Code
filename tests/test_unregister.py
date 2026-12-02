import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src import app as app_module


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.activities = {
            "Chess Club": {"participants": ["Student@Example.com", "other@example.com"]},
            "Art Club": {"participants": ["Student@Example.com"]},
        }
        self.activities_patch = patch.object(app_module, "activities", self.activities)
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = TestClient(app_module.app)

    def test_unregister_removes_only_matching_participant_from_activity(self):
        response = self.client.delete(
            "/activities/Chess Club/signup", params={"email": " student@example.com "}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.activities["Chess Club"]["participants"], ["other@example.com"])
        self.assertEqual(self.activities["Art Club"]["participants"], ["Student@Example.com"])
        self.assertEqual(
            self.client.get("/activities").json()["Chess Club"]["participants"],
            ["other@example.com"],
        )

    def test_missing_activity_or_participant_and_empty_email(self):
        for path, email, status in (
            ("/activities/Missing/signup", "student@example.com", 404),
            ("/activities/Chess Club/signup", "missing@example.com", 404),
            ("/activities/Chess Club/signup", "  ", 400),
        ):
            with self.subTest(path=path, email=email):
                response = self.client.delete(path, params={"email": email})
                self.assertEqual(response.status_code, status)
        self.assertEqual(
            self.activities["Chess Club"]["participants"],
            ["Student@Example.com", "other@example.com"],
        )


if __name__ == "__main__":
    unittest.main()
