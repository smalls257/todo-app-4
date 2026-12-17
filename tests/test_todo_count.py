"""Tests for the GET /api/todos/count endpoint."""

import os

from fastapi.testclient import TestClient

from todo_app.main import app


client = TestClient(app)


class TestGetCount:
    """Tests for GET /api/todos/count."""

    def test_count_returns_zero_when_db_is_empty(self, tmp_path):
        """Arrange: an empty database.
        Act: Call GET /api/todos/count.
        Assert: Returns 200 with count=0.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.get("/api/todos/count")

        assert response.status_code == 200
        data = response.json()
        assert data == {"count": 0}

    def test_count_returns_correct_total(self, tmp_path):
        """Arrange: a database with several todos.
        Act: Call GET /api/todos/count.
        Assert: Returns 200 with count equal to the number of todos.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Buy groceries"})
        client.post("/api/todos", json={"title": "Walk the dog"})
        client.post("/api/todos", json={"title": "Write tests"})

        response = client.get("/api/todos/count")

        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 3

    def test_count_unaffected_by_toggle(self, tmp_path):
        """Arrange: a database with open todos.
        Act: Toggle todos between open and completed states.
        Assert: The total count remains unchanged.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Task 1"})
        resp2 = client.post("/api/todos", json={"title": "Task 2"})

        response = client.get("/api/todos/count")
        assert response.json()["count"] == 2

        client.patch(f"/api/todos/{resp1.json()['id']}", json={"done": True})

        response = client.get("/api/todos/count")
        assert response.json()["count"] == 2

        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})

        response = client.get("/api/todos/count")
        assert response.json()["count"] == 2

    def test_count_reflects_deleted_todos(self, tmp_path):
        """Arrange: a database with todos that are later deleted.
        Act: Create todos, delete one, then call GET /api/todos/count.
        Assert: Returns the count after deletion.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Task 1"})
        resp2 = client.post("/api/todos", json={"title": "Task 2"})
        client.delete(f"/api/todos/{resp2.json()['id']}")

        response = client.get("/api/todos/count")

        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 1

    def test_count_json_shape(self, tmp_path):
        """Arrange: a database with some todos.
        Act: Call GET /api/todos/count.
        Assert: Response JSON has exactly the key 'count' with an int value.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "X"})
        client.post("/api/todos", json={"title": "Y"})

        response = client.get("/api/todos/count")

        assert response.status_code == 200
        data = response.json()
        assert set(data.keys()) == {"count"}
        assert isinstance(data["count"], int)
