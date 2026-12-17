"""Tests for the DELETE /api/todos/completed endpoint."""

import os

from fastapi.testclient import TestClient

from todo_app.main import app


client = TestClient(app)


class TestDeleteCompletedTodos:
    """Tests for DELETE /api/todos/completed."""

    def test_delete_completed_removes_completed_todos(self, tmp_path):
        """Arrange: a database with open and completed todos.
        Act: Call DELETE /api/todos/completed.
        Assert: Returns 200 with correct number of deleted todos.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Open task"})
        resp2 = client.post("/api/todos", json={"title": "Done task"})
        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})
        resp3 = client.post("/api/todos", json={"title": "Another done"})
        client.patch(f"/api/todos/{resp3.json()['id']}", json={"done": True})

        response = client.delete("/api/todos/completed")

        assert response.status_code == 200
        data = response.json()
        assert data["deleted"] == 2

    def test_delete_completed_preserves_open_todos(self, tmp_path):
        """Arrange: a database with open and completed todos.
        Act: Delete all completed todos.
        Assert: Only open todos remain in the list.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Open task"})
        resp2 = client.post("/api/todos", json={"title": "Done task"})
        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})

        client.delete("/api/todos/completed")

        todos = client.get("/api/todos").json()
        assert len(todos) == 1
        assert todos[0]["title"] == "Open task"
        assert todos[0]["done"] is False

    def test_delete_completed_returns_zero_when_no_completed(self, tmp_path):
        """Arrange: a database with only open todos.
        Act: Call DELETE /api/todos/completed.
        Assert: Returns 200 with deleted=0.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Task 1"})
        client.post("/api/todos", json={"title": "Task 2"})
        client.post("/api/todos", json={"title": "Task 3"})

        response = client.delete("/api/todos/completed")

        assert response.status_code == 200
        data = response.json()
        assert data["deleted"] == 0

    def test_delete_completed_returns_zero_when_db_empty(self, tmp_path):
        """Arrange: an empty database.
        Act: Call DELETE /api/todos/completed.
        Assert: Returns 200 with deleted=0.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.delete("/api/todos/completed")

        assert response.status_code == 200
        data = response.json()
        assert data["deleted"] == 0

    def test_delete_completed_all_done_returns_total_count(self, tmp_path):
        """Arrange: a database where every todo is completed.
        Act: Call DELETE /api/todos/completed.
        Assert: Returns 200 with deleted equal to total todo count.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Task 1"})
        resp2 = client.post("/api/todos", json={"title": "Task 2"})
        resp3 = client.post("/api/todos", json={"title": "Task 3"})
        client.patch(f"/api/todos/{resp1.json()['id']}", json={"done": True})
        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})
        client.patch(f"/api/todos/{resp3.json()['id']}", json={"done": True})

        response = client.delete("/api/todos/completed")

        assert response.status_code == 200
        data = response.json()
        assert data["deleted"] == 3
        assert client.get("/api/todos").json() == []

    def test_delete_completed_json_shape(self, tmp_path):
        """Arrange: a database with a completed todo.
        Act: Call DELETE /api/todos/completed.
        Assert: Response has exactly the key 'deleted' with an int value.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Done thing"})
        client.patch(f"/api/todos/{resp.json()['id']}", json={"done": True})

        response = client.delete("/api/todos/completed")

        assert response.status_code == 200
        data = response.json()
        assert set(data.keys()) == {"deleted"}
        assert isinstance(data["deleted"], int)

    def test_delete_completed_idempotent(self, tmp_path):
        """Arrange: a database with completed todos that have been deleted.
        Act: Call DELETE /api/todos/completed twice in a row.
        Assert: Second call returns deleted=0.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Repeat"})
        client.patch(f"/api/todos/{resp.json()['id']}", json={"done": True})

        client.delete("/api/todos/completed")
        response = client.delete("/api/todos/completed")

        assert response.status_code == 200
        assert response.json()["deleted"] == 0
