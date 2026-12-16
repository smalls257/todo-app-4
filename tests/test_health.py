"""Tests for the health endpoint of the Todo app."""

from fastapi.testclient import TestClient

from todo_app.main import app


client = TestClient(app)


class TestHealthEndpoint:
    """Tests for GET /health."""

    def test_health_returns_200(self):
        """Arrange: none needed — TestClient is ready.
        Act: Call GET /health.
        Assert: Status code is 200.
        """
        response = client.get("/health")

        assert response.status_code == 200

    def test_health_returns_ok_status(self):
        """Arrange: none needed.
        Act: Call GET /health.
        Assert: Response body is {"status": "ok"}.
        """
        response = client.get("/health")

        assert response.json() == {"status": "ok"}

    def test_health_method_not_allowed(self):
        """Arrange: none needed.
        Act: Send POST to /health (only GET is allowed).
        Assert: Status code is 405 Method Not Allowed.
        """
        response = client.post("/health")

        assert response.status_code == 405
