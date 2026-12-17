"""Tests for the PATCH /api/todos/{id}/toggle endpoint."""

import os

from fastapi.testclient import TestClient

from todo_app.main import app


client = TestClient(app)


class TestToggleTodo:
    """Tests for PATCH /api/todos/{id}/toggle."""

    def test_toggle_flips_open_to_completed(self, tmp_path):
        """Arrange: a database with an open todo.
        Act: Call PATCH /api/todos/{id}/toggle on that todo.
        Assert: Returns the todo with done=True.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Buy milk"})
        todo_id = resp.json()["id"]

        response = client.patch(f"/api/todos/{todo_id}/toggle")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == todo_id
        assert data["title"] == "Buy milk"
        assert data["done"] is True

    def test_toggle_flips_completed_to_open(self, tmp_path):
        """Arrange: a database with a completed todo.
        Act: Call PATCH /api/todos/{id}/toggle on that todo.
        Assert: Returns the todo with done=False.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Walk the dog"})
        todo_id = resp.json()["id"]
        client.patch(f"/api/todos/{todo_id}", json={"done": True})

        response = client.patch(f"/api/todos/{todo_id}/toggle")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == todo_id
        assert data["done"] is False

    def test_toggle_returns_404_when_todo_not_found(self, tmp_path):
        """Arrange: an empty database.
        Act: Call PATCH /api/todos/999/toggle.
        Assert: Returns 404 with detail "Todo not found".
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.patch("/api/todos/999/toggle")

        assert response.status_code == 404
        data = response.json()
        assert data["detail"] == "Todo not found"

    def test_toggle_persists_the_flip(self, tmp_path):
        """Arrange: a database with an open todo.
        Act: Toggle it to completed, then list all todos.
        Assert: The todo remains completed in the list.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Study"})
        todo_id = resp.json()["id"]

        client.patch(f"/api/todos/{todo_id}/toggle")
        todos = client.get("/api/todos").json()

        todo = next(t for t in todos if t["id"] == todo_id)
        assert todo["done"] is True

    def test_toggle_preserves_created_at(self, tmp_path):
        """Arrange: a database with an open todo.
        Act: Toggle the todo.
        Assert: The returned created_at matches the original creation time.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Preserve this"})
        created_at = resp.json()["created_at"]

        response = client.patch(f"/api/todos/{resp.json()['id']}/toggle")

        assert response.status_code == 200
        assert response.json()["created_at"] == created_at

    def test_toggle_json_shape(self, tmp_path):
        """Arrange: a database with an open todo.
        Act: Toggle the todo via PATCH.
        Assert: Response has exactly keys id, title, done, created_at.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Shape check"})
        response = client.patch(f"/api/todos/{resp.json()['id']}/toggle")

        assert response.status_code == 200
        data = response.json()
        assert set(data.keys()) == {"id", "title", "done", "created_at"}
        assert isinstance(data["id"], int)
        assert isinstance(data["title"], str)
        assert isinstance(data["done"], bool)
