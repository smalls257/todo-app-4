"""Tests for the GET /api/todos/completed/count endpoint."""

import os

from fastapi.testclient import TestClient

from todo_app.main import app


client = TestClient(app)


class TestGetCompletedCount:
    """Tests for GET /api/todos/completed/count."""

    def test_completed_count_returns_zero_when_db_is_empty(self, tmp_path):
        """Arrange: an empty database.
        Act: Call GET /api/todos/completed/count.
        Assert: Returns 200 with count=0.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.get("/api/todos/completed/count")

        assert response.status_code == 200
        data = response.json()
        assert data == {"count": 0}

    def test_completed_count_returns_zero_when_all_open(self, tmp_path):
        """Arrange: a database with only open (undone) todos.
        Act: Call GET /api/todos/completed/count.
        Assert: Returns 200 with count=0.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Task A"})
        client.post("/api/todos", json={"title": "Task B"})
        client.post("/api/todos", json={"title": "Task C"})

        response = client.get("/api/todos/completed/count")

        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 0

    def test_completed_count_returns_correct_mixed(self, tmp_path):
        """Arrange: a database with a mix of open and completed todos.
        Act: Call GET /api/todos/completed/count.
        Assert: Returns correct count of completed todos.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Open task"})
        resp2 = client.post("/api/todos", json={"title": "Done task"})
        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})
        resp3 = client.post("/api/todos", json={"title": "Another open"})

        response = client.get("/api/todos/completed/count")

        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 1

    def test_completed_count_returns_all_done(self, tmp_path):
        """Arrange: a database where every todo is completed.
        Act: Call GET /api/todos/completed/count.
        Assert: count equals total todos.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Task 1"})
        resp2 = client.post("/api/todos", json={"title": "Task 2"})
        resp3 = client.post("/api/todos", json={"title": "Task 3"})
        client.patch(f"/api/todos/{resp1.json()['id']}", json={"done": True})
        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})
        client.patch(f"/api/todos/{resp3.json()['id']}", json={"done": True})

        response = client.get("/api/todos/completed/count")

        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 3

    def test_completed_count_reflects_toggle(self, tmp_path):
        """Arrange: a database with open todos.
        Act: Toggle some to completed, then call the endpoint.
        Assert: Count increases for each toggle.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Task 1"})
        resp2 = client.post("/api/todos", json={"title": "Task 2"})

        response = client.get("/api/todos/completed/count")
        assert response.json()["count"] == 0

        client.patch(f"/api/todos/{resp1.json()['id']}", json={"done": True})

        response = client.get("/api/todos/completed/count")
        assert response.json()["count"] == 1

        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})

        response = client.get("/api/todos/completed/count")
        assert response.json()["count"] == 2

    def test_completed_count_reflects_delete(self, tmp_path):
        """Arrange: a database with completed todos.
        Act: Delete a completed todo, then call the endpoint.
        Assert: Count decreases by one.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "To delete"})
        resp2 = client.post("/api/todos", json={"title": "To keep"})
        client.patch(f"/api/todos/{resp1.json()['id']}", json={"done": True})
        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})

        response = client.get("/api/todos/completed/count")
        assert response.json()["count"] == 2

        client.delete(f"/api/todos/{resp1.json()['id']}")

        response = client.get("/api/todos/completed/count")
        assert response.json()["count"] == 1

    def test_completed_count_json_shape(self, tmp_path):
        """Arrange: a database with some todos.
        Act: Call GET /api/todos/completed/count.
        Assert: Response JSON has exactly the key 'count' with an int value.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Shape check"})
        client.patch(f"/api/todos/{resp.json()['id']}", json={"done": True})

        response = client.get("/api/todos/completed/count")

        assert response.status_code == 200
        data = response.json()
        assert set(data.keys()) == {"count"}
        assert isinstance(data["count"], int)
