"""Tests for the Todo API endpoints."""

import os

import pytest
from fastapi.testclient import TestClient

from todo_app.main import app


client = TestClient(app)


class TestGetTodos:
    """Tests for GET /api/todos."""

    def test_get_todos_returns_empty_list(self, tmp_path):
        """Arrange: an empty database via tmp_path.
        Act: Call GET /api/todos.
        Assert: Returns 200 with an empty list.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.get("/api/todos")

        assert response.status_code == 200
        assert response.json() == []

    def test_get_todos_returns_items_oldest_first(self, tmp_path):
        """Arrange: a database with two todos in order.
        Act: Call GET /api/todos.
        Assert: Returns todos ordered oldest first.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Second"})
        client.post("/api/todos", json={"title": "First"})

        response = client.get("/api/todos")

        assert response.status_code == 200
        todos = response.json()
        assert len(todos) == 2
        assert todos[0]["title"] == "Second"
        assert todos[1]["title"] == "First"
        assert todos[0]["done"] is False
        assert todos[1]["done"] is False
        assert isinstance(todos[0]["id"], int)
        assert isinstance(todos[1]["id"], int)


class TestCreateTodo:
    """Tests for POST /api/todos."""

    def test_create_todo_returns_201_and_todo(self, tmp_path):
        """Arrange: an empty database via tmp_path.
        Act: POST a todo with title "Buy groceries".
        Assert: Returns 201 with the created todo.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.post("/api/todos", json={"title": "Buy groceries"})

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Buy groceries"
        assert data["done"] is False
        assert isinstance(data["id"], int)
        assert "created_at" in data

    def test_create_todo_trims_whitespace_in_title(self, tmp_path):
        """Arrange: an empty database via tmp_path.
        Act: POST a todo with leading/trailing whitespace in the title.
        Assert: Returns 201 with the title stripped.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.post("/api/todos", json={"title": "  Wash dishes  "})

        assert response.status_code == 201
        assert response.json()["title"] == "Wash dishes"

    def test_create_todo_empty_title_returns_422(self, tmp_path):
        """Arrange: an empty database via tmp_path.
        Act: POST a todo with an empty title.
        Assert: Returns 422 with an error detail.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.post("/api/todos", json={"title": ""})

        assert response.status_code == 422

    def test_create_todo_whitespace_only_title_returns_422(self, tmp_path):
        """Arrange: an empty database via tmp_path.
        Act: POST a todo with only whitespace in the title.
        Assert: Returns 422 with an error detail.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.post("/api/todos", json={"title": "   "})

        assert response.status_code == 422


class TestUpdateTodo:
    """Tests for PATCH /api/todos/{id}."""

    def test_update_todo_returns_updated_todo(self, tmp_path):
        """Arrange: a database with a todo.
        Act: PATCH the todo to mark it as done.
        Assert: Returns 200 with the updated todo.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        create_response = client.post("/api/todos", json={"title": "Learn FastAPI"})
        todo_id = create_response.json()["id"]

        response = client.patch(f"/api/todos/{todo_id}", json={"done": True})

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == todo_id
        assert data["done"] is True
        assert data["title"] == "Learn FastAPI"

    def test_update_todo_unknown_id_returns_404(self, tmp_path):
        """Arrange: an empty database via tmp_path.
        Act: PATCH a todo with an id that does not exist.
        Assert: Returns 404 with an error detail.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.patch("/api/todos/9999", json={"done": True})

        assert response.status_code == 404


class TestDeleteTodo:
    """Tests for DELETE /api/todos/{id}."""

    def test_delete_todo_returns_204(self, tmp_path):
        """Arrange: a database with a todo.
        Act: DELETE the todo by its id.
        Assert: Returns 204 with no content.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        create_response = client.post("/api/todos", json={"title": "Delete me"})
        todo_id = create_response.json()["id"]

        response = client.delete(f"/api/todos/{todo_id}")

        assert response.status_code == 204

    def test_delete_todo_removes_from_list(self, tmp_path):
        """Arrange: a database with a todo, then delete it.
        Act: GET /api/todos after deletion.
        Assert: The todo is no longer returned.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        create_response = client.post("/api/todos", json={"title": "Gone soon"})
        todo_id = create_response.json()["id"]

        client.delete(f"/api/todos/{todo_id}")

        response = client.get("/api/todos")

        assert response.status_code == 200
        assert response.json() == []

    def test_delete_todo_unknown_id_returns_404(self, tmp_path):
        """Arrange: an empty database via tmp_path.
        Act: DELETE a todo with an id that does not exist.
        Assert: Returns 404 with an error detail.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.delete("/api/todos/9999")

        assert response.status_code == 404
