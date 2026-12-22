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


def test_list_activities_when_empty(client, activity_data):
    activity_data.clear()

    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == {}


def test_signup_first_participant_in_empty_activity(client, activity_data):
    activity_data["Robotics & Chess"]["participants"].clear()
    email = "new@example.com"

    response = client.post(ACTIVITY_URL, params={"email": email})

    assert response.status_code == 200
    assert client.get("/activities").json()["Robotics & Chess"]["participants"] == [email]


@pytest.mark.parametrize("email", ["", " \t\n"])
def test_signup_rejects_empty_or_whitespace_email(client, activity_data, email):
    activity_data["Robotics & Chess"]["participants"].clear()

    response = client.post(ACTIVITY_URL, params={"email": email})

    assert response.status_code == 422
    assert response.json()["detail"] == "Email cannot be empty"
    assert client.get("/activities").json()["Robotics & Chess"]["participants"] == []


def test_signup_when_student_is_in_another_activity(client, activity_data):
    email = "student+test@example.com"
    activity_data["Robotics & Chess"]["participants"].remove(email)

    response = client.post(ACTIVITY_URL, params={"email": email})

    assert response.status_code == 200
    activities = client.get("/activities").json()
    assert activities["Robotics & Chess"]["participants"] == ["other@example.com", email]
    assert activities["Other Activity"]["participants"] == [email]


def test_repeated_signup_does_not_add_duplicate(client):
    params = {"email": "new@example.com"}
    assert client.post(ACTIVITY_URL, params=params).status_code == 200
    before = client.get("/activities").json()

    response = client.post(ACTIVITY_URL, params=params)

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert client.get("/activities").json() == before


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
    before = client.get("/activities").json()

    response = getattr(client, method)(ACTIVITY_URL)

    assert response.status_code == 422
    assert client.get("/activities").json() == before
