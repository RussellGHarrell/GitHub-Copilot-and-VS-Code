import pytest


def test_unregister_removes_matching_participant_only_from_selected_activity(client, activities):
    # Arrange
    email = " student@example.com "

    # Act
    response = client.delete("/activities/Chess Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": "Unregistered Student@Example.com from Chess Club"}
    assert activities["Chess Club"]["participants"] == ["other@example.com"]
    assert activities["Art Club"]["participants"] == ["Student@Example.com"]
    assert client.get("/activities").json()["Chess Club"]["participants"] == ["other@example.com"]


@pytest.mark.parametrize(
    ("activity", "params", "status", "detail"),
    [
        ("Missing", {"email": "student@example.com"}, 404, "Activity not found"),
        ("Chess Club", {"email": "missing@example.com"}, 404, "Student is not signed up for this activity"),
        ("Chess Club", {"email": "  "}, 400, "Email cannot be empty"),
    ],
)
def test_unregister_rejects_invalid_requests(client, activities, activity, params, status, detail):
    # Arrange
    original_participants = activities["Chess Club"]["participants"].copy()

    # Act
    response = client.delete(f"/activities/{activity}/signup", params=params)

    # Assert
    assert response.status_code == status
    assert response.json()["detail"] == detail
    assert activities["Chess Club"]["participants"] == original_participants


def test_unregister_requires_email(client, activities):
    # Arrange
    original_participants = activities["Chess Club"]["participants"].copy()

    # Act
    response = client.delete("/activities/Chess Club/signup")

    # Assert
    assert response.status_code == 422
    assert activities["Chess Club"]["participants"] == original_participants
