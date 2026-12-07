import pytest
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_health_check(client):
    """Test 1: Health endpoint returns 200 OK."""
    response = client.get("/health")
    data = response.get_json()

    assert response.status_code == 200
    assert data["status"] == "ok"
    assert data["app"] == "Notes API"


def test_create_and_get_note(client):
    """Test 2: Create a new note and fetch it by ID."""
    create_resp = client.post(
        "/notes",
        json={"title": "Test Note", "content": "Hello CI/CD"},
    )
    created = create_resp.get_json()

    assert create_resp.status_code == 201
    assert created["title"] == "Test Note"
    assert created["content"] == "Hello CI/CD"

    get_resp = client.get(f"/notes/{created['id']}")
    fetched = get_resp.get_json()

    assert get_resp.status_code == 200
    assert fetched["id"] == created["id"]
