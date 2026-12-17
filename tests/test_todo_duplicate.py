"""Tests for the POST /api/todos/{id}/duplicate endpoint."""

import os

from fastapi.testclient import TestClient

from todo_app.main import app


client = TestClient(app)


class TestDuplicateTodo:
    """Tests for POST /api/todos/{id}/duplicate."""

    def test_duplicate_returns_201_with_new_todo(self, tmp_path):
        """Arrange: a database with an open todo.
        Act: POST /api/todos/{id}/duplicate on that todo.
        Assert: Returns 201 with the duplicated todo.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Buy milk"})
        todo_id = resp.json()["id"]

        response = client.post(f"/api/todos/{todo_id}/duplicate")

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Buy milk (copy)"
        assert data["done"] is False

    def test_duplicate_of_completed_todo_is_not_completed(self, tmp_path):
        """Arrange: a database with a completed todo.
        Act: POST /api/todos/{id}/duplicate on that completed todo.
        Assert: Returns 201 with done=False (copy is always open).
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Walk the dog"})
        todo_id = resp.json()["id"]
        client.patch(f"/api/todos/{todo_id}", json={"done": True})

        response = client.post(f"/api/todos/{todo_id}/duplicate")

        assert response.status_code == 201
        data = response.json()
        assert data["done"] is False

    def test_duplicate_returns_404_when_todo_not_found(self, tmp_path):
        """Arrange: an empty database.
        Act: POST /api/todos/999/duplicate.
        Assert: Returns 404 with detail "Todo not found".
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.post("/api/todos/999/duplicate")

        assert response.status_code == 404
        data = response.json()
        assert data["detail"] == "Todo not found"

    def test_duplicate_does_not_modify_original(self, tmp_path):
        """Arrange: a database with an open todo.
        Act: Duplicate the todo.
        Assert: The original todo is unchanged (done still False).
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Original task"})
        original_id = resp.json()["id"]

        client.post(f"/api/todos/{original_id}/duplicate")

        original = next(
            t for t in client.get("/api/todos").json() if t["id"] == original_id
        )
        assert original["done"] is False
        assert original["title"] == "Original task"

    def test_duplicate_creates_separate_todo(self, tmp_path):
        """Arrange: a database with one todo.
        Act: Duplicate it, then list all todos.
        Assert: Two todos exist and only the new one has "(copy)" in the title.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Shared task"})
        client.post(f"/api/todos/{resp.json()['id']}/duplicate")

        todos = client.get("/api/todos").json()
        assert len(todos) == 2
        titles = {t["title"] for t in todos}
        assert titles == {"Shared task", "Shared task (copy)"}

    def test_duplicate_json_shape(self, tmp_path):
        """Arrange: a database with a todo.
        Act: Duplicate it via POST.
        Assert: Response has exactly keys id, title, done, created_at.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Shape check"})
        response = client.post(f"/api/todos/{resp.json()['id']}/duplicate")

        assert response.status_code == 201
        data = response.json()
        assert set(data.keys()) == {"id", "title", "done", "created_at"}
        assert isinstance(data["id"], int)
        assert isinstance(data["title"], str)
        assert isinstance(data["done"], bool)
        assert isinstance(data["created_at"], str)

    def test_duplicate_of_done_todo_not_modified(self, tmp_path):
        """Arrange: a database with a completed todo.
        Act: Duplicate it.
        Assert: The original remains completed and is not renamed.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp = client.post("/api/todos", json={"title": "Completed task"})
        todo_id = resp.json()["id"]
        client.patch(f"/api/todos/{todo_id}", json={"done": True})

        client.post(f"/api/todos/{todo_id}/duplicate")

        original = next(
            t for t in client.get("/api/todos").json() if t["id"] == todo_id
        )
        assert original["done"] is True
        assert original["title"] == "Completed task"
