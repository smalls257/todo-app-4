"""Tests for the GET /todos/stats web endpoint."""

import os

from fastapi.testclient import TestClient

from todo_app.main import app


client = TestClient(app)


class TestWebGetStats:
    """Tests for GET /todos/stats (web route)."""

    def test_stats_returns_zero_counts_when_empty_db(self, tmp_path):
        """Arrange: an empty database.
        Act: Call GET /todos/stats.
        Assert: Returns 200 with total=0, completed=0.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.get("/todos/stats")

        assert response.status_code == 200
        data = response.json()
        assert data == {"total": 0, "completed": 0}

    def test_stats_returns_correct_counts_mixed(self, tmp_path):
        """Arrange: a database with a mix of open and completed todos.
        Act: Call GET /todos/stats.
        Assert: Returns correct total and completed counts.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Open task"})
        resp2 = client.post("/api/todos", json={"title": "Done task"})
        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})
        resp3 = client.post("/api/todos", json={"title": "Another open"})

        response = client.get("/todos/stats")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert data["completed"] == 1

    def test_stats_returns_all_done(self, tmp_path):
        """Arrange: a database where every todo is completed.
        Act: Call GET /todos/stats.
        Assert: total equals completed.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Task 1"})
        resp2 = client.post("/api/todos", json={"title": "Task 2"})
        client.patch(f"/api/todos/{resp1.json()['id']}", json={"done": True})
        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})

        response = client.get("/todos/stats")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert data["completed"] == 2

    def test_stats_returns_all_open(self, tmp_path):
        """Arrange: a database with only open todos.
        Act: Call GET /todos/stats.
        Assert: completed is 0 and total reflects all todos.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Task A"})
        client.post("/api/todos", json={"title": "Task B"})
        client.post("/api/todos", json={"title": "Task C"})

        response = client.get("/todos/stats")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        assert data["completed"] == 0

    def test_stats_reflects_deleted_todos(self, tmp_path):
        """Arrange: a database with todos that are later deleted.
        Act: Create todos, delete one, then call GET /todos/stats.
        Assert: Returns the counts after deletion.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Task 1"})
        resp2 = client.post("/api/todos", json={"title": "Task 2"})
        client.delete(f"/api/todos/{resp2.json()['id']}")

        response = client.get("/todos/stats")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["completed"] == 0

    def test_stats_json_shape(self, tmp_path):
        """Arrange: a database with some todos.
        Act: Call GET /todos/stats.
        Assert: Response JSON has exactly the keys 'total' and 'completed' — both ints.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "X"})

        response = client.get("/todos/stats")

        assert response.status_code == 200
        data = response.json()
        assert set(data.keys()) == {"total", "completed"}
        assert isinstance(data["total"], int)
        assert isinstance(data["completed"], int)

    def test_stats_independent_of_open_key(self, tmp_path):
        """Arrange: a database with a mix of open and completed todos.
        Act: Call GET /todos/stats.
        Assert: Response does not contain an 'open' key (only total and completed).
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Task"})
        client.patch(f"/api/todos/{resp.json()['id']}", json={"done": True})

        response = client.get("/todos/stats")

        assert response.status_code == 200
        data = response.json()
        assert "open" not in data
        assert "done" not in data
