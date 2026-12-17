"""Tests for the GET /api/todos/completed/ids endpoint."""

import os

from fastapi.testclient import TestClient

from todo_app.main import app


client = TestClient(app)


class TestGetCompletedIds:
    """Tests for GET /api/todos/completed/ids."""

    def test_completed_ids_returns_empty_list_when_db_is_empty(self, tmp_path):
        """Arrange: an empty database.
        Act: Call GET /api/todos/completed/ids.
        Assert: Returns 200 with an empty list.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        response = client.get("/api/todos/completed/ids")

        assert response.status_code == 200
        data = response.json()
        assert data == {"ids": []}

    def test_completed_ids_returns_empty_list_when_all_open(self, tmp_path):
        """Arrange: a database with only open (undone) todos.
        Act: Call GET /api/todos/completed/ids.
        Assert: Returns 200 with an empty list.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        client.post("/api/todos", json={"title": "Task A"})
        client.post("/api/todos", json={"title": "Task B"})
        client.post("/api/todos", json={"title": "Task C"})

        response = client.get("/api/todos/completed/ids")

        assert response.status_code == 200
        data = response.json()
        assert data == {"ids": []}

    def test_completed_ids_returns_ids_of_completed_todos(self, tmp_path):
        """Arrange: a database with a mix of open and completed todos.
        Act: Call GET /api/todos/completed/ids.
        Assert: Returns only the IDs of completed todos.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Open task"})
        resp2 = client.post("/api/todos", json={"title": "Done task"})
        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})
        resp3 = client.post("/api/todos", json={"title": "Another open"})

        response = client.get("/api/todos/completed/ids")

        assert response.status_code == 200
        data = response.json()
        assert data == {"ids": [resp2.json()["id"]]}

    def test_completed_ids_ordered_by_creation_time(self, tmp_path):
        """Arrange: a database with multiple completed todos created in order.
        Act: Call GET /api/todos/completed/ids.
        Assert: Returns IDs ordered by created_at (oldest first).
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Third created"})
        resp2 = client.post("/api/todos", json={"title": "First created"})
        resp3 = client.post("/api/todos", json={"title": "Second created"})

        # Complete them in reverse creation order
        client.patch(f"/api/todos/{resp3.json()['id']}", json={"done": True})
        client.patch(f"/api/todos/{resp1.json()['id']}", json={"done": True})
        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})

        response = client.get("/api/todos/completed/ids")

        assert response.status_code == 200
        data = response.json()
        # IDs should be ordered by creation time (oldest first), not completion order
        assert data["ids"] == [resp1.json()["id"], resp2.json()["id"], resp3.json()["id"]]

    def test_completed_ids_excludes_open_among_multiple(self, tmp_path):
        """Arrange: three todos — done, open, done — in sequence.
        Act: Call GET /api/todos/completed/ids.
        Assert: Only the IDs of the two completed todos are returned.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Done A"})
        resp2 = client.post("/api/todos", json={"title": "Open B"})
        resp3 = client.post("/api/todos", json={"title": "Done C"})
        client.patch(f"/api/todos/{resp1.json()['id']}", json={"done": True})
        client.patch(f"/api/todos/{resp3.json()['id']}", json={"done": True})

        response = client.get("/api/todos/completed/ids")

        assert response.status_code == 200
        data = response.json()
        assert len(data["ids"]) == 2
        assert resp1.json()["id"] in data["ids"]
        assert resp3.json()["id"] in data["ids"]
        assert resp2.json()["id"] not in data["ids"]

    def test_completed_ids_reflects_toggle_to_completed(self, tmp_path):
        """Arrange: a database with open todos.
        Act: Toggle one to completed, then call the endpoint.
        Assert: Its ID appears in the returned list.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Task 1"})
        resp2 = client.post("/api/todos", json={"title": "Task 2"})

        response = client.get("/api/todos/completed/ids")
        assert response.json()["ids"] == []

        client.patch(f"/api/todos/{resp1.json()['id']}", json={"done": True})

        response = client.get("/api/todos/completed/ids")
        assert response.json()["ids"] == [resp1.json()["id"]]

    def test_completed_ids_reflects_toggle_back_to_open(self, tmp_path):
        """Arrange: a database with a completed todo.
        Act: Toggle it back to open, then call the endpoint.
        Assert: Its ID no longer appears in the list.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Task 1"})
        client.patch(f"/api/todos/{resp1.json()['id']}", json={"done": True})

        response = client.get("/api/todos/completed/ids")
        assert response.json()["ids"] == [resp1.json()["id"]]

        client.patch(f"/api/todos/{resp1.json()['id']}", json={"done": False})

        response = client.get("/api/todos/completed/ids")
        assert response.json()["ids"] == []

    def test_completed_ids_reflects_delete(self, tmp_path):
        """Arrange: a database with completed todos.
        Act: Delete one completed todo, then call the endpoint.
        Assert: Its ID is no longer in the list.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Task 1"})
        resp2 = client.post("/api/todos", json={"title": "Task 2"})
        client.patch(f"/api/todos/{resp1.json()['id']}", json={"done": True})
        client.patch(f"/api/todos/{resp2.json()['id']}", json={"done": True})

        response = client.get("/api/todos/completed/ids")
        assert len(response.json()["ids"]) == 2

        client.delete(f"/api/todos/{resp1.json()['id']}")

        response = client.get("/api/todos/completed/ids")
        assert response.json()["ids"] == [resp2.json()["id"]]

    def test_completed_ids_json_shape(self, tmp_path):
        """Arrange: a database with some completed todos.
        Act: Call GET /api/todos/completed/ids.
        Assert: Response JSON has exactly the key 'ids' with a list of ints.
        """
        db_path = tmp_path / "test.db"
        os.environ["TODO_DB"] = str(db_path)

        resp1 = client.post("/api/todos", json={"title": "Task 1"})
        resp2 = client.post("/api/todos", json={"title": "Task 2"})
        resp3 = client.post("/api/todos", json={"title": "Task 3"})
        client.patch(f"/api/todos/{resp1.json()['id']}", json={"done": True})
        client.patch(f"/api/todos/{resp3.json()['id']}", json={"done": True})

        response = client.get("/api/todos/completed/ids")

        assert response.status_code == 200
        data = response.json()
        assert set(data.keys()) == {"ids"}
        assert isinstance(data["ids"], list)
        for item in data["ids"]:
            assert isinstance(item, int)
