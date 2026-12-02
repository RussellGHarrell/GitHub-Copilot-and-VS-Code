import pytest


def test_signup_normalizes_email_and_adds_participant(client, activities):
    # Arrange
    email = "  NewStudent@Example.com "

    # Act
    response = client.post("/activities/Chess Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": "Signed up newstudent@example.com for Chess Club"}
    assert activities["Chess Club"]["participants"] == [
        "Student@Example.com",
        "other@example.com",
        "newstudent@example.com",
    ]
    assert activities["Art Club"]["participants"] == ["Student@Example.com"]


@pytest.mark.parametrize(
    ("activity", "params", "status", "detail"),
    [
        ("Chess Club", {"email": " student@example.com "}, 400, "Student already signed up for this activity"),
        ("Missing", {"email": "student@example.com"}, 404, "Activity not found"),
        ("Chess Club", {"email": "  "}, 400, "Email cannot be empty"),
    ],
)
def test_signup_rejects_invalid_requests(client, activities, activity, params, status, detail):
    # Arrange
    original_participants = activities["Chess Club"]["participants"].copy()

    # Act
    response = client.post(f"/activities/{activity}/signup", params=params)

    # Assert
    assert response.status_code == status
    assert response.json()["detail"] == detail
    assert activities["Chess Club"]["participants"] == original_participants


def test_signup_requires_email(client, activities):
    # Arrange
    original_participants = activities["Chess Club"]["participants"].copy()

    # Act
    response = client.post("/activities/Chess Club/signup")

    # Assert
    assert response.status_code == 422
    assert activities["Chess Club"]["participants"] == original_participants
