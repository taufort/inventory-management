"""
Tests for purchase order API endpoints.
"""
import pytest

import mock_data


@pytest.fixture(autouse=True)
def reset_purchase_orders():
    """Purchase orders live in a shared in-memory list: restore it around each test."""
    saved = list(mock_data.purchase_orders)
    mock_data.purchase_orders.clear()
    yield
    mock_data.purchase_orders[:] = saved


def first_backlog_item(client):
    """Return the first backlog item."""
    return client.get("/api/backlog").json()[0]


def po_request(backlog_item_id, **overrides):
    """Build a valid purchase order request body."""
    body = {
        "backlog_item_id": backlog_item_id,
        "supplier_name": "Acme Supply",
        "quantity": 100,
        "unit_cost": 12.5,
        "expected_delivery_date": "2026-01-15",
        "notes": "Rush order",
    }
    body.update(overrides)
    return body


class TestPurchaseOrderEndpoints:
    """Test suite for purchase order endpoints."""

    def test_create_purchase_order(self, client):
        """Test creating a purchase order for a backlog item."""
        item = first_backlog_item(client)
        response = client.post("/api/purchase-orders", json=po_request(item["id"]))
        assert response.status_code == 201

        po = response.json()
        assert po["backlog_item_id"] == item["id"]
        assert po["supplier_name"] == "Acme Supply"
        assert po["quantity"] == 100
        assert po["unit_cost"] == 12.5
        assert po["expected_delivery_date"] == "2026-01-15"
        assert po["status"] == "Pending"
        assert "T" in po["created_date"]
        assert po["notes"] == "Rush order"
        assert po["id"]

    def test_get_purchase_order_by_backlog_item(self, client):
        """Test retrieving the purchase order created for a backlog item."""
        item = first_backlog_item(client)
        created = client.post("/api/purchase-orders", json=po_request(item["id"])).json()

        response = client.get(f"/api/purchase-orders/{item['id']}")
        assert response.status_code == 200
        assert response.json() == created

    def test_get_nonexistent_purchase_order(self, client):
        """Test getting a purchase order for an item that has none."""
        item = first_backlog_item(client)
        response = client.get(f"/api/purchase-orders/{item['id']}")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_backlog_reflects_purchase_order(self, client):
        """Test that the backlog exposes the purchase order id after creation."""
        item = first_backlog_item(client)
        assert item["has_purchase_order"] is False
        assert item["purchase_order_id"] is None

        po = client.post("/api/purchase-orders", json=po_request(item["id"])).json()

        updated = next(b for b in client.get("/api/backlog").json() if b["id"] == item["id"])
        assert updated["has_purchase_order"] is True
        assert updated["purchase_order_id"] == po["id"]

    def test_create_purchase_order_twice_conflicts(self, client):
        """Test that a second purchase order for the same item is rejected."""
        item = first_backlog_item(client)
        client.post("/api/purchase-orders", json=po_request(item["id"]))

        response = client.post("/api/purchase-orders", json=po_request(item["id"]))
        assert response.status_code == 409

    def test_create_purchase_order_unknown_backlog_item(self, client):
        """Test creating a purchase order for a backlog item that doesn't exist."""
        response = client.post("/api/purchase-orders", json=po_request("nonexistent-999"))
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    @pytest.mark.parametrize("overrides", [
        {"quantity": 0},
        {"quantity": -5},
        {"unit_cost": -1},
        {"supplier_name": "   "},
        {"expected_delivery_date": "15/01/2026"},
    ])
    def test_create_purchase_order_invalid_values(self, client, overrides):
        """Test that invalid purchase order values are rejected."""
        item = first_backlog_item(client)
        response = client.post("/api/purchase-orders", json=po_request(item["id"], **overrides))
        assert response.status_code == 400
        assert mock_data.purchase_orders == []
