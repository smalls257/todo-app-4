"""Tests for the GET /api/todos/search endpoint."""

import os

from fastapi.testclient import TestClient

from todo_app.main import app


client = TestClient(app)


class TestSearchTodos:
    """Tests for GET /api/todos/search."""

    def test_search_returns_matching_todos(self, tmp_path):
        """Arrange: a database with several todos.
        Act: Search for a substring present in one title.
        Assert: Returns the matching todo only.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Buy groceries"})
        client.post("/api/todos", json={"title": "Walk the dog"})
        client.post("/api/todos", json={"title": "Buy coffee"})

        response = client.get("/api/todos/search?q=Buy")

        assert response.status_code == 200
        todos = response.json()
        assert len(todos) == 2
        titles = {t["title"] for t in todos}
        assert titles == {"Buy groceries", "Buy coffee"}

    def test_search_is_case_insensitive(self, tmp_path):
        """Arrange: a database with a todo titled 'Groceries'.
        Act: Search for 'groceries' in lowercase.
        Assert: The todo is still returned.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Groceries"})
        client.post("/api/todos", json={"title": "Laundry"})

        response = client.get("/api/todos/search?q=groceries")

        assert response.status_code == 200
        todos = response.json()
        assert len(todos) == 1
        assert todos[0]["title"] == "Groceries"

    def test_search_returns_empty_list_when_no_match(self, tmp_path):
        """Arrange: a database with some todos.
        Act: Search for a substring that matches nothing.
        Assert: Returns 200 with an empty list.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Buy groceries"})
        client.post("/api/todos", json={"title": "Walk the dog"})

        response = client.get("/api/todos/search?q=xyz")

        assert response.status_code == 200
        assert response.json() == []

    def test_search_empty_query_returns_empty_list(self, tmp_path):
        """Arrange: a database with todos.
        Act: Search with an empty query string.
        Assert: Returns 200 with an empty list.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Buy groceries"})

        response = client.get("/api/todos/search?q=")

        assert response.status_code == 200
        assert response.json() == []

    def test_search_returns_no_query_param_returns_422(self, tmp_path):
        """Arrange: a database with some todos.
        Act: Call /api/todos/search without the q parameter.
        Assert: Returns 422 (FastAPI validation error).
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Buy groceries"})

        response = client.get("/api/todos/search")

        assert response.status_code == 422

    def test_search_ordered_by_creation_time(self, tmp_path):
        """Arrange: multiple todos where search matches several created in order.
        Act: Search with a query matching all of them.
        Assert: Results are returned in creation order (oldest first).
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Buy milk"})
        client.post("/api/todos", json={"title": "Buy bread"})
        client.post("/api/todos", json={"title": "Buy eggs"})

        response = client.get("/api/todos/search?q=Buy")

        assert response.status_code == 200
        todos = response.json()
        assert len(todos) == 3
        assert todos[0]["title"] == "Buy milk"
        assert todos[1]["title"] == "Buy bread"
        assert todos[2]["title"] == "Buy eggs"

    def test_search_matches_substring_in_middle(self, tmp_path):
        """Arrange: todos with a common word in the middle.
        Act: Search for that middle word.
        Assert: All matching todos are returned.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Clean the kitchen"})
        client.post("/api/todos", json={"title": "Mop the kitchen floor"})
        client.post("/api/todos", json={"title": "Wash dishes"})

        response = client.get("/api/todos/search?q=kitchen")

        assert response.status_code == 200
        todos = response.json()
        assert len(todos) == 2
        titles = {t["title"] for t in todos}
        assert titles == {"Clean the kitchen", "Mop the kitchen floor"}

    def test_search_escapes_sql_wildcard_percent(self, tmp_path):
        """Arrange: todos with a literal percent sign and one without.
        Act: Search for the literal string with %.
        Assert: Only the todo containing the literal % is returned.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "100% organic"})
        client.post("/api/todos", json={"title": "100 percent organic"})
        client.post("/api/todos", json={"title": "Buy apples"})

        response = client.get("/api/todos/search?q=100%25")

        assert response.status_code == 200
        todos = response.json()
        assert len(todos) == 1
        assert todos[0]["title"] == "100% organic"

    def test_search_escapes_sql_wildcard_underscore(self, tmp_path):
        """Arrange: todos with a literal underscore and one without.
        Act: Search for the literal string with _.
        Assert: Only the todo containing the literal _ is returned.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "todo_list"})
        client.post("/api/todos", json={"title": "todo app"})
        client.post("/api/todos", json={"title": "todo list"})

        response = client.get("/api/todos/search?q=todo_list")

        assert response.status_code == 200
        todos = response.json()
        assert len(todos) == 1
        assert todos[0]["title"] == "todo_list"
