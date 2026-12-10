"""
Tests for task API endpoints.
"""
import pytest

import mock_data


@pytest.fixture(autouse=True)
def reset_tasks():
    """Tasks live in a shared in-memory list: empty it around each test."""
    mock_data.tasks.clear()
    yield
    mock_data.tasks.clear()


def create_task(client, **overrides):
    """Create a task and return the response."""
    body = {"title": "Check Q4 stock", "priority": "high", "dueDate": "2026-01-10"}
    body.update(overrides)
    return client.post("/api/tasks", json=body)


class TestTaskEndpoints:
    """Test suite for task endpoints."""

    def test_get_tasks_empty(self, client):
        """Test that no tasks exist before any creation."""
        response = client.get("/api/tasks")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_task(self, client):
        """Test creating a task."""
        response = create_task(client)
        assert response.status_code == 201

        task = response.json()
        assert task["title"] == "Check Q4 stock"
        assert task["priority"] == "high"
        assert task["dueDate"] == "2026-01-10"
        assert task["status"] == "pending"
        # API ids must not collide with the client's numeric mock task ids
        assert isinstance(task["id"], str)
        assert not task["id"].isdigit()

    def test_get_tasks_newest_first(self, client):
        """Test that tasks are listed newest first with unique ids."""
        first = create_task(client, title="First").json()
        second = create_task(client, title="Second").json()

        data = client.get("/api/tasks").json()
        assert [t["id"] for t in data] == [second["id"], first["id"]]
        assert first["id"] != second["id"]

    def test_toggle_task(self, client):
        """Test toggling a task between pending and completed."""
        task = create_task(client).json()

        response = client.patch(f"/api/tasks/{task['id']}")
        assert response.status_code == 200
        assert response.json()["status"] == "completed"

        response = client.patch(f"/api/tasks/{task['id']}")
        assert response.json()["status"] == "pending"

    def test_delete_task(self, client):
        """Test deleting a task."""
        task = create_task(client).json()

        response = client.delete(f"/api/tasks/{task['id']}")
        assert response.status_code == 200
        assert client.get("/api/tasks").json() == []

    def test_task_id_not_reused_after_delete(self, client):
        """Test that deleting a task does not make a new task reuse a live id."""
        first = create_task(client, title="First").json()
        second = create_task(client, title="Second").json()
        client.delete(f"/api/tasks/{first['id']}")

        third = create_task(client, title="Third").json()
        assert third["id"] != second["id"]

    @pytest.mark.parametrize("method", ["patch", "delete"])
    def test_nonexistent_task(self, client, method):
        """Test toggling or deleting a task that doesn't exist."""
        response = getattr(client, method)("/api/tasks/task-999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    @pytest.mark.parametrize("overrides", [
        {"title": "   "},
        {"priority": "urgent"},
        {"dueDate": "10/01/2026"},
    ])
    def test_create_task_invalid_values(self, client, overrides):
        """Test that invalid task values are rejected."""
        response = create_task(client, **overrides)
        assert response.status_code == 400
        assert mock_data.tasks == []
