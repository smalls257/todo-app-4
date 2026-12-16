"""Tests for the GET /api/todos/open endpoint."""

import os

from fastapi.testclient import TestClient

from todo_app.main import app


client = TestClient(app)


class TestGetOpenTodos:
    """Tests for GET /api/todos/open."""

    def test_open_todos_returns_only_unfinished(self, tmp_path):
        """Arrange: a database with a mix of open and completed todos.
        Act: Call GET /api/todos/open.
        Assert: Only the unfinished todo is returned.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Finish this"})
        create_resp = client.post("/api/todos", json={"title": "Open task"})
        open_id = create_resp.json()["id"]
        client.patch(f"/api/todos/{open_id}", json={"done": True})

        response = client.get("/api/todos/open")

        assert response.status_code == 200
        todos = response.json()
        assert len(todos) == 1
        assert todos[0]["title"] == "Finish this"
        assert todos[0]["done"] is False

    def test_open_todos_returns_empty_list_when_empty_db(self, tmp_path):
        """Arrange: an empty database.
        Act: Call GET /api/todos/open.
        Assert: Returns 200 with an empty list.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.get("/api/todos/open")

        assert response.status_code == 200
        assert response.json() == []

    def test_open_todos_returns_empty_list_when_all_completed(self, tmp_path):
        """Arrange: a database where all todos are completed.
        Act: Call GET /api/todos/open.
        Assert: Returns 200 with an empty list.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        create_resp = client.post("/api/todos", json={"title": "Done task"})
        client.patch(f"/api/todos/{create_resp.json()['id']}", json={"done": True})

        response = client.get("/api/todos/open")

        assert response.status_code == 200
        assert response.json() == []

    def test_open_todos_ordered_oldest_first(self, tmp_path):
        """Arrange: a database with multiple open todos created in order.
        Act: Call GET /api/todos/open.
        Assert: Returns open todos ordered by created_at (oldest first).
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Third"})
        client.post("/api/todos", json={"title": "First"})
        client.post("/api/todos", json={"title": "Second"})

        response = client.get("/api/todos/open")

        assert response.status_code == 200
        todos = response.json()
        assert len(todos) == 3
        assert todos[0]["title"] == "Third"
        assert todos[1]["title"] == "First"
        assert todos[2]["title"] == "Second"

    def test_open_todos_excludes_completed_among_multiple(self, tmp_path):
        """Arrange: three todos — open, done, open — in sequence.
        Act: Call GET /api/todos/open.
        Assert: Only the two open todos are returned, in creation order.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Open A"})
        resp2 = client.post("/api/todos", json={"title": "Closed"})
        resp3 = client.post("/api/todos", json={"title": "Open B"})
        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})

        response = client.get("/api/todos/open")

        assert response.status_code == 200
        todos = response.json()
        assert len(todos) == 2
        assert todos[0]["title"] == "Open A"
        assert todos[1]["title"] == "Open B"
        assert todos[0]["done"] is False
        assert todos[1]["done"] is False
