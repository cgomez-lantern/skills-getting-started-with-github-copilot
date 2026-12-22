import pytest


ACTIVITY_URL = "/activities/Robotics%20%26%20Chess/signup"
EMAIL = "student+test@example.com"


def test_unregister_and_sign_up_again(client):
    params = {"email": EMAIL}

    response = client.delete(ACTIVITY_URL, params=params)

    assert response.status_code == 200
    assert response.json()["message"] == f"Unregistered {EMAIL} from Robotics & Chess"
    activities = client.get("/activities").json()
    assert activities["Robotics & Chess"]["participants"] == ["other@example.com"]
    assert activities["Other Activity"]["participants"] == [EMAIL]
    assert client.post(ACTIVITY_URL, params=params).status_code == 200
    assert EMAIL in client.get("/activities").json()["Robotics & Chess"]["participants"]


def test_unregister_removes_duplicate_entries(client, activity_data):
    activity_data["Robotics & Chess"]["participants"].append(EMAIL)

    response = client.delete(ACTIVITY_URL, params={"email": EMAIL})

    assert response.status_code == 200
    assert client.get("/activities").json()["Robotics & Chess"]["participants"] == [
        "other@example.com"
    ]


def test_unregister_last_participant_then_repeat(client, activity_data):
    activity_data["Robotics & Chess"]["participants"] = [EMAIL]
    params = {"email": EMAIL}

    assert client.delete(ACTIVITY_URL, params=params).status_code == 200
    before = client.get("/activities").json()
    assert before["Robotics & Chess"]["participants"] == []

    response = client.delete(ACTIVITY_URL, params=params)

    assert response.status_code == 404
    assert response.json()["detail"] == "Student not signed up for this activity"
    assert client.get("/activities").json() == before


@pytest.mark.parametrize(
    ("url", "email", "detail"),
    [
        ("/activities/Missing/signup", EMAIL, "Activity not found"),
        (ACTIVITY_URL, "missing@example.com", "Student not signed up for this activity"),
    ],
)
def test_unregister_unknown_activity_or_participant(client, activity_data, url, email, detail):
    before = list(activity_data["Robotics & Chess"]["participants"])

    response = client.delete(url, params={"email": email})

    assert response.status_code == 404
    assert response.json()["detail"] == detail
    assert client.get("/activities").json()["Robotics & Chess"]["participants"] == before
