"""Tests for the web page (GET /, POST /todos, toggle, delete) of the Todo app."""

import os

import pytest
from fastapi.testclient import TestClient

from todo_app.main import _todo_row, app


# Clients with different redirect behaviour
client = TestClient(app)
client_no_redirect = TestClient(app, follow_redirects=False)


class TestTodoRowHelper:
    """Tests for the _todo_row HTML helper function."""

    def test_todo_row_unchosen_escapes_html_in_title(self):
        """Arrange: a todo dict with an HTML-like title.
        Act: Call _todo_row.
        Assert: Title is escaped (no <b> tags in output).
        """
        result = _todo_row({"id": 1, "title": "<b>x</b>", "done": False, "created_at": ""})

        assert "<b>x</b>" not in result
        assert "&lt;b&gt;x&lt;/b&gt;" in result

    def test_todo_row_checked_has_line_through(self):
        """Arrange: a completed todo.
        Act: Call _todo_row.
        Assert: Output includes text-decoration: line-through.
        """
        result = _todo_row({"id": 1, "title": "Done item", "done": True, "created_at": ""})

        assert "text-decoration: line-through" in result

    def test_todo_row_unchecked_has_no_line_through(self):
        """Arrange: an unfinished todo.
        Act: Call _todo_row.
        Assert: Output does not include text-decoration: line-through.
        """
        result = _todo_row({"id": 1, "title": "Open item", "done": False, "created_at": ""})

        assert "text-decoration: line-through" not in result

    def test_todo_row_toggle_button_label_done(self):
        """Arrange: an unfinished todo.
        Act: Call _todo_row.
        Assert: Toggle button says 'Done'.
        """
        result = _todo_row({"id": 42, "title": "Item", "done": False, "created_at": ""})

        assert "Done" in result
        assert f'/todos/42/toggle' in result

    def test_todo_row_toggle_button_label_undo(self):
        """Arrange: a completed todo.
        Act: Call _todo_row.
        Assert: Toggle button says 'Undo'.
        """
        result = _todo_row({"id": 42, "title": "Item", "done": True, "created_at": ""})

        assert "Undo" in result

    def test_todo_row_has_delete_button(self):
        """Arrange: any todo.
        Act: Call _todo_row.
        Assert: Output includes a Delete button with the correct action.
        """
        result = _todo_row({"id": 7, "title": "Item", "done": False, "created_at": ""})

        assert "Delete" in result
        assert '/todos/7/delete' in result


# ---------------------------------------------------------------------------
# GET /
# ---------------------------------------------------------------------------


class TestIndexPage:
    """Tests for GET /."""

    def test_index_returns_200(self, tmp_path):
        """Arrange: an empty database.
        Act: Call GET /.
        Assert: Status code is 200.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.get("/")

        assert response.status_code == 200

    def test_index_html_contains_title(self, tmp_path):
        """Arrange: an empty database.
        Act: Call GET /.
        Assert: HTML contains the title element <title>Todo</title>.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.get("/")

        assert "<title>Todo</title>" in response.text

    def test_index_contains_add_form(self, tmp_path):
        """Arrange: an empty database.
        Act: Call GET /.
        Assert: Page contains the add form with action /todos.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.get("/")

        assert 'action="/todos"' in response.text
        assert 'method="post"' in response.text
        assert '<button type="submit">Add</button>' in response.text

    def test_index_lists_todo_in_html(self, tmp_path):
        """Arrange: a database with one todo.
        Act: Call GET /.
        Assert: The todo title appears in the page.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Buy milk"})

        response = client.get("/")

        assert "Buy milk" in response.text

    def test_index_lists_todo_struck_through_when_done(self, tmp_path):
        """Arrange: a completed todo via the API.
        Act: Call GET /.
        Assert: The todo title is displayed with line-through style.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        create_resp = client.post("/api/todos", json={"title": "Finish test"})
        client.patch(f"/api/todos/{create_resp.json()['id']}", json={"done": True})

        response = client.get("/")

        assert "text-decoration: line-through" in response.text

    def test_index_escaped_html_in_title(self, tmp_path):
        """Arrange: a todo with HTML characters in the title.
        Act: Call GET /.
        Assert: HTML is escaped in the page (not rendered).
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "<b>x</b>"})

        response = client.get("/")

        assert "&lt;b&gt;x&lt;/b&gt;" in response.text
        assert "<b>x</b>" not in response.text

    def test_index_contains_inline_css(self, tmp_path):
        """Arrange: an empty database.
        Act: Call GET /.
        Assert: The page contains the expected inline styles.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.get("/")

        assert "system-ui" in response.text
        assert "max-width: 32rem" in response.text
        assert ".todo-row" in response.text

    def test_index_contains_h1_todo(self, tmp_path):
        """Arrange: an empty database.
        Act: Call GET /.
        Assert: Page has <h1>Todo</h1>.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.get("/")

        assert "<h1>Todo</h1>" in response.text


# ---------------------------------------------------------------------------
# POST /todos (form)
# ---------------------------------------------------------------------------


class TestCreateTodoForm:
    """Tests for POST /todos (web form)."""

    def test_create_todo_form_redirects(self, tmp_path):
        """Arrange: an empty database.
        Act: POST /todos with a title.
        Assert: Returns 303 redirect to /.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client_no_redirect.post("/todos", data={"title": "Walk the dog"})

        assert response.status_code == 303
        assert response.headers["location"] == "/"

    def test_create_todo_form_adds_todo(self, tmp_path):
        """Arrange: an empty database.
        Act: POST /todos with a title.
        Assert: The todo is stored and visible on the index page.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/todos", data={"title": "Walk the dog"})
        response = client.get("/")

        assert "Walk the dog" in response.text

    def test_create_todo_form_empty_title_ignored(self, tmp_path):
        """Arrange: an empty database.
        Act: POST /todos with an empty title.
        Assert: Returns 303 redirect without adding a todo.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client_no_redirect.post("/todos", data={"title": ""})

        assert response.status_code == 303
        assert response.headers["location"] == "/"
        # Verify no todo was added (check for actual div, not CSS class in style block)
        assert '<div class="todo-row">' not in client.get("/").text

    def test_create_todo_form_whitespace_only_title_ignored(self, tmp_path):
        """Arrange: an empty database.
        Act: POST /todos with a whitespace-only title.
        Assert: Returns 303 redirect without adding a todo.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client_no_redirect.post("/todos", data={"title": "   "})

        assert response.status_code == 303
        assert response.headers["location"] == "/"
        assert '<div class="todo-row">' not in client.get("/").text

    def test_create_todo_form_strips_title(self, tmp_path):
        """Arrange: an empty database.
        Act: POST /todos with leading/trailing whitespace.
        Assert: Todo is stored with stripped title.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/todos", data={"title": "  Clean room  "})
        response = client.get("/")

        assert "Clean room" in response.text
        assert "  Clean room  " not in response.text

    def test_create_todo_form_follow_redirect_shows_todo(self, tmp_path):
        """Arrange: an empty database.
        Act: POST /todos and follow the redirect.
        Assert: The redirected GET / shows the new todo.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.post("/todos", data={"title": "Follow redirect"}, follow_redirects=True)

        assert response.status_code == 200
        assert "Follow redirect" in response.text


# ---------------------------------------------------------------------------
# POST /todos/{id}/toggle
# ---------------------------------------------------------------------------


class TestToggleTodo:
    """Tests for POST /todos/{id}/toggle."""

    def test_toggle_todo_redirects(self, tmp_path):
        """Arrange: a database with a todo.
        Act: POST /todos/{id}/toggle.
        Assert: Returns 303 redirect.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        create_resp = client.post("/api/todos", json={"title": "Toggle me"})
        todo_id = create_resp.json()["id"]

        response = client_no_redirect.post(f"/todos/{todo_id}/toggle")

        assert response.status_code == 303
        assert response.headers["location"] == "/"

    def test_toggle_todo_marks_as_done(self, tmp_path):
        """Arrange: an unfinished todo.
        Act: POST /todos/{id}/toggle.
        Assert: The todo is marked done (line-through appears).
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        create_resp = client.post("/api/todos", json={"title": "Mark done"})
        todo_id = create_resp.json()["id"]

        client.post(f"/todos/{todo_id}/toggle")
        response = client.get("/")

        assert "text-decoration: line-through" in response.text
        assert "Mark done" in response.text

    def test_toggle_todo_unchecks(self, tmp_path):
        """Arrange: a completed todo.
        Act: POST /todos/{id}/toggle.
        Assert: The todo is marked undone (line-through disappears).
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        create_resp = client.post("/api/todos", json={"title": "Mark undone"})
        todo_id = create_resp.json()["id"]

        client.post(f"/todos/{todo_id}/toggle")  # mark done
        client.post(f"/todos/{todo_id}/toggle")  # mark undone
        response = client.get("/")

        assert "text-decoration: line-through" not in response.text

    def test_toggle_todo_unknown_id_returns_404(self, tmp_path):
        """Arrange: an empty database.
        Act: POST /todos/9999/toggle.
        Assert: Returns 404.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client_no_redirect.post("/todos/9999/toggle")

        assert response.status_code == 404


# ---------------------------------------------------------------------------
# POST /todos/{id}/delete
# ---------------------------------------------------------------------------


class TestDeleteTodoForm:
    """Tests for POST /todos/{id}/delete."""

    def test_delete_todo_form_redirects(self, tmp_path):
        """Arrange: a database with a todo.
        Act: POST /todos/{id}/delete.
        Assert: Returns 303 redirect.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        create_resp = client.post("/api/todos", json={"title": "Delete me"})
        todo_id = create_resp.json()["id"]

        response = client_no_redirect.post(f"/todos/{todo_id}/delete")

        assert response.status_code == 303
        assert response.headers["location"] == "/"

    def test_delete_todo_form_removes_todo(self, tmp_path):
        """Arrange: a database with a todo.
        Act: POST /todos/{id}/delete.
        Assert: The todo no longer appears on the index page.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        create_resp = client.post("/api/todos", json={"title": "Gone forever"})
        todo_id = create_resp.json()["id"]

        client.post(f"/todos/{todo_id}/delete")
        response = client.get("/")

        assert "Gone forever" not in response.text

    def test_delete_todo_form_unknown_id_returns_404(self, tmp_path):
        """Arrange: an empty database.
        Act: POST /todos/9999/delete.
        Assert: Returns 404.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client_no_redirect.post("/todos/9999/delete")

        assert response.status_code == 404

    def test_delete_todo_form_removes_toggle_and_delete_buttons(self, tmp_path):
        """Arrange: a database with a todo, then delete it via form.
        Act: GET /.
        Assert: No todo-row divs in the page.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        create_resp = client.post("/api/todos", json={"title": "Removable"})
        todo_id = create_resp.json()["id"]

        client.post(f"/todos/{todo_id}/delete")
        response = client.get("/")

        assert '<div class="todo-row">' not in response.text
