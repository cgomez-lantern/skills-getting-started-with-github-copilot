import pytest


ACTIVITY_URL = "/activities/Robotics%20%26%20Chess/signup"


def test_root_redirects_to_the_web_app(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_list_activities(client, activity_data):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == activity_data


def test_signup_updates_only_the_selected_activity(client):
    email = "new+student@example.com"

    response = client.post(ACTIVITY_URL, params={"email": email})

    assert response.status_code == 200
    assert response.json()["message"] == f"Signed up {email} for Robotics & Chess"
    activities = client.get("/activities").json()
    assert activities["Robotics & Chess"]["participants"] == [
        "student+test@example.com",
        "other@example.com",
        email,
    ]
    assert activities["Other Activity"]["participants"] == ["student+test@example.com"]


@pytest.mark.parametrize(
    ("url", "params", "status", "detail"),
    [
        (ACTIVITY_URL, {"email": "student+test@example.com"}, 400,
         "Student already signed up for this activity"),
        ("/activities/Missing/signup", {"email": "student@example.com"}, 404,
         "Activity not found"),
    ],
)
def test_signup_rejects_duplicate_or_missing_activity(client, activity_data, url, params, status, detail):
    before = list(activity_data["Robotics & Chess"]["participants"])

    response = client.post(url, params=params)

    assert response.status_code == status
    assert response.json()["detail"] == detail
    assert client.get("/activities").json()["Robotics & Chess"]["participants"] == before


@pytest.mark.parametrize("method", ["post", "delete"])
def test_signup_endpoint_requires_email(client, method):
    response = getattr(client, method)(ACTIVITY_URL)

    assert response.status_code == 422
