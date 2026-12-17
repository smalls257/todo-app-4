"""Tests for the GET /api/todos/stats endpoint."""

import os

from fastapi.testclient import TestClient

from todo_app.main import app


client = TestClient(app)


class TestGetStats:
    """Tests for GET /api/todos/stats."""

    def test_stats_returns_empty_counts_when_empty_db(self, tmp_path):
        """Arrange: an empty database.
        Act: Call GET /api/todos/stats.
        Assert: Returns 200 with total=0, completed=0, open=0.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.get("/api/todos/stats")

        assert response.status_code == 200
        data = response.json()
        assert data == {"total": 0, "completed": 0, "open": 0}

    def test_stats_returns_correct_counts_mixed(self, tmp_path):
        """Arrange: a database with a mix of open and completed todos.
        Act: Call GET /api/todos/stats.
        Assert: Returns correct total, done, and open counts.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Open task"})
        resp2 = client.post("/api/todos", json={"title": "Done task"})
        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})
        resp3 = client.post("/api/todos", json={"title": "Another open"})

        response = client.get("/api/todos/stats")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert data["completed"] == 1
        assert data["open"] == 2

    def test_stats_returns_all_done(self, tmp_path):
        """Arrange: a database where every todo is completed.
        Act: Call GET /api/todos/stats.
        Assert: total equals done and open is 0.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Task 1"})
        resp2 = client.post("/api/todos", json={"title": "Task 2"})
        client.patch(f"/api/todos/{resp1.json()['id']}", json={"done": True})
        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})

        response = client.get("/api/todos/stats")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert data["completed"] == 2
        assert data["open"] == 0

    def test_stats_returns_all_open(self, tmp_path):
        """Arrange: a database with only open (undone) todos.
        Act: Call GET /api/todos/stats.
        Assert: total equals open and done is 0.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Task A"})
        client.post("/api/todos", json={"title": "Task B"})
        client.post("/api/todos", json={"title": "Task C"})

        response = client.get("/api/todos/stats")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert data["completed"] == 0
        assert data["open"] == 3

    def test_stats_returns_single_todo(self, tmp_path):
        """Arrange: a database with exactly one todo.
        Act: Call GET /api/todos/stats.
        Assert: total=1 and either done=1 or open=1.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Only one"})

        response = client.get("/api/todos/stats")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["completed"] == 0
        assert data["open"] == 1

    def test_stats_json_shape(self, tmp_path):
        """Arrange: a database with some todos.
        Act: Call GET /api/todos/stats.
        Assert: Response JSON has exactly the keys total, completed, open — all ints.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "X"})

        response = client.get("/api/todos/stats")

        assert response.status_code == 200
        data = response.json()
        assert set(data.keys()) == {"total", "completed", "open"}
        assert isinstance(data["total"], int)
        assert isinstance(data["completed"], int)
        assert isinstance(data["open"], int)
