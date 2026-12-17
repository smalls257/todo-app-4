"""Tests for the GET /api/version endpoint."""

from fastapi.testclient import TestClient

from todo_app.main import app


client = TestClient(app)


class TestGetVersion:
    """Tests for GET /api/version."""

    def test_version_returns_200(self):
        """Arrange: none needed — TestClient is ready.
        Act: Call GET /api/version.
        Assert: Status code is 200.
        """
        response = client.get("/api/version")

        assert response.status_code == 200

    def test_version_returns_version_1_0_0(self):
        """Arrange: none needed.
        Act: Call GET /api/version.
        Assert: Response body is {"version": "1.0.0"}.
        """
        response = client.get("/api/version")

        assert response.json() == {"version": "1.0.0"}

    def test_version_json_shape(self):
        """Arrange: none needed.
        Act: Call GET /api/version.
        Assert: Response JSON has exactly the key 'version' with a string value.
        """
        response = client.get("/api/version")

        data = response.json()
        assert set(data.keys()) == {"version"}
        assert isinstance(data["version"], str)

    def test_version_method_not_allowed(self):
        """Arrange: none needed.
        Act: Send POST to /api/version (only GET is allowed).
        Assert: Status code is 405 Method Not Allowed.
        """
        response = client.post("/api/version")

        assert response.status_code == 405
