import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.activities_patch = patch.dict(
            activities,
            {
                "Test Activity": {
                    "description": "Test",
                    "schedule": "Monday",
                    "max_participants": 10,
                    "participants": ["student+test@example.com", "other@example.com"],
                },
                "Other Activity": {
                    "description": "Test",
                    "schedule": "Tuesday",
                    "max_participants": 10,
                    "participants": ["student+test@example.com"],
                },
            },
            clear=True,
        )
        self.activities_patch.start()
        self.addCleanup(self.activities_patch.stop)
        self.client = TestClient(app)

    def test_unregister_and_sign_up_again(self):
        url = "/activities/Test%20Activity/signup"
        params = {"email": "student+test@example.com"}

        response = self.client.delete(url, params=params)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            self.client.get("/activities").json()["Test Activity"]["participants"],
            ["other@example.com"],
        )
        self.assertEqual(activities["Other Activity"]["participants"], [params["email"]])
        self.assertEqual(self.client.post(url, params=params).status_code, 200)

    def test_unregister_removes_duplicate_entries(self):
        activities["Test Activity"]["participants"].append("student+test@example.com")

        response = self.client.delete(
            "/activities/Test%20Activity/signup", params={"email": "student+test@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities["Test Activity"]["participants"], ["other@example.com"])

    def test_unregister_unknown_activity_or_participant(self):
        for activity, email in (
            ("Missing Activity", "student@example.com"),
            ("Test Activity", "missing@example.com"),
        ):
            with self.subTest(activity=activity):
                response = self.client.delete(
                    f"/activities/{activity}/signup", params={"email": email}
                )
                self.assertEqual(response.status_code, 404)
        self.assertEqual(
            activities["Test Activity"]["participants"],
            ["student+test@example.com", "other@example.com"],
        )


if __name__ == "__main__":
    unittest.main()
