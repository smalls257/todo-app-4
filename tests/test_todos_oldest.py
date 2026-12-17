"""Tests for the GET /todos/oldest endpoint."""

import os

from fastapi.testclient import TestClient

from todo_app.main import app


client = TestClient(app)


class TestGetOldestTodo:
    """Tests for GET /todos/oldest."""

    def test_oldest_returns_404_when_db_is_empty(self, tmp_path):
        """Arrange: an empty database.
        Act: Call GET /todos/oldest.
        Assert: Returns 404 with detail.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.get("/todos/oldest")

        assert response.status_code == 404
        data = response.json()
        assert data["detail"] == "No open todos"

    def test_oldest_returns_404_when_all_completed(self, tmp_path):
        """Arrange: a database with todos that are all completed.
        Act: Call GET /todos/oldest.
        Assert: Returns 404 with detail.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Task A"})
        resp2 = client.post("/api/todos", json={"title": "Task B"})
        client.patch(f"/api/todos/{resp1.json()['id']}", json={"done": True})
        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})

        response = client.get("/todos/oldest")

        assert response.status_code == 404
        data = response.json()
        assert data["detail"] == "No open todos"

    def test_oldest_returns_single_open_todo(self, tmp_path):
        """Arrange: a database with exactly one open todo.
        Act: Call GET /todos/oldest.
        Assert: Returns 200 with that todo.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Only open task"})

        response = client.get("/todos/oldest")

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Only open task"
        assert data["done"] is False
        assert data["id"] == resp.json()["id"]
        assert "created_at" in data

    def test_oldest_returns_first_created_when_timestamps_match(self, tmp_path):
        """Arrange: a database with multiple open todos created rapidly.
        Act: Call GET /todos/oldest.
        Assert: Returns the todo with the earliest created_at, breaking ties by id.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "First created"})
        resp2 = client.post("/api/todos", json={"title": "Second created"})
        resp3 = client.post("/api/todos", json={"title": "Third created"})

        response = client.get("/todos/oldest")

        assert response.status_code == 200
        data = response.json()
        # All created_at are the same (same second), so id ASC breaks the tie.
        assert data["title"] == "First created"
        assert data["id"] == resp1.json()["id"]

    def test_oldest_skips_completed_todos(self, tmp_path):
        """Arrange: a database where the first-created todo is completed.
        Act: Call GET /todos/oldest.
        Assert: Returns the next oldest open todo.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Already done"})
        resp2 = client.post("/api/todos", json={"title": "Still open"})
        resp3 = client.post("/api/todos", json={"title": "Also still open"})
        client.patch(f"/api/todos/{resp1.json()['id']}", json={"done": True})

        response = client.get("/todos/oldest")

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Still open"
        assert data["id"] == resp2.json()["id"]

    def test_oldest_tiebreaker_by_id(self, tmp_path):
        """Arrange: a database with two open todos sharing the same created_at.
        Act: Call GET /todos/oldest.
        Assert: Returns the one with the lower id.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Higher id"})
        resp2 = client.post("/api/todos", json={"title": "Lower id"})

        # Both have the same created_at, so id ASC breaks the tie.
        # resp2 was created second and should have a higher id.
        # Verify our assumption about id ordering.
        assert resp2.json()["id"] > resp1.json()["id"]

        response = client.get("/todos/oldest")

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Higher id"
        assert data["id"] == resp1.json()["id"]

    def test_oldest_json_shape(self, tmp_path):
        """Arrange: a database with an open todo.
        Act: Call GET /todos/oldest.
        Assert: Response JSON has keys id, title, done, created_at.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Shape check"})

        response = client.get("/todos/oldest")

        assert response.status_code == 200
        data = response.json()
        assert set(data.keys()) == {"id", "title", "done", "created_at"}
        assert isinstance(data["id"], int)
        assert isinstance(data["title"], str)
        assert isinstance(data["done"], bool)
        assert isinstance(data["created_at"], str)
