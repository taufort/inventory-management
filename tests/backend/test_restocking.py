"""
Tests for restocking order API endpoints.
"""
from datetime import datetime, timedelta

import pytest

import mock_data


@pytest.fixture(autouse=True)
def reset_restocking_orders():
    """Restocking orders live in a shared in-memory list: empty it around each test."""
    mock_data.restocking_orders.clear()
    yield
    mock_data.restocking_orders.clear()


def get_forecasts_by_sku(client):
    """Return demand forecasts keyed by SKU."""
    return {f["item_sku"]: f for f in client.get("/api/demand").json()}


class TestRestockingEndpoints:
    """Test suite for restocking order endpoints."""

    def test_get_restocking_orders_empty(self, client):
        """Test that no restocking orders exist before any submission."""
        response = client.get("/api/restocking-orders")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_restocking_order(self, client):
        """Test submitting a valid restocking order."""
        response = client.post("/api/restocking-orders", json={
            "budget": 10000,
            "items": [{"sku": "WDG-001", "quantity": 10}],
        })
        assert response.status_code == 201

        order = response.json()
        for field in ["id", "order_number", "items", "total_cost", "budget",
                      "submitted_date", "lead_time_days", "expected_delivery", "status"]:
            assert field in order
        assert order["status"] == "Submitted"
        assert order["order_number"].startswith("RST-")
        assert order["items"][0]["name"] == "Industrial Widget Type A"

    def test_restocking_order_total_uses_forecast_prices(self, client):
        """Test that the total is computed from server-side forecast unit costs."""
        forecasts = get_forecasts_by_sku(client)
        items = [{"sku": "WDG-001", "quantity": 10}, {"sku": "FLT-405", "quantity": 20}]

        response = client.post("/api/restocking-orders", json={"budget": 100000, "items": items})
        assert response.status_code == 201

        expected = sum(i["quantity"] * forecasts[i["sku"]]["unit_cost"] for i in items)
        assert abs(response.json()["total_cost"] - expected) < 0.01

    def test_restocking_order_lead_time_is_slowest_item(self, client):
        """Test that lead time is the max of item lead times and drives expected delivery."""
        forecasts = get_forecasts_by_sku(client)
        skus = ["WDG-001", "MTR-304", "FLT-405"]

        response = client.post("/api/restocking-orders", json={
            "budget": 100000,
            "items": [{"sku": sku, "quantity": 1} for sku in skus],
        })
        assert response.status_code == 201

        order = response.json()
        expected_lead = max(forecasts[sku]["lead_time_days"] for sku in skus)
        assert order["lead_time_days"] == expected_lead

        submitted = datetime.fromisoformat(order["submitted_date"])
        delivery = datetime.fromisoformat(order["expected_delivery"])
        assert delivery - submitted == timedelta(days=expected_lead)

    def test_restocking_order_over_budget(self, client):
        """Test that an order costing more than the budget is rejected."""
        response = client.post("/api/restocking-orders", json={
            "budget": 1,
            "items": [{"sku": "WDG-001", "quantity": 10}],
        })
        assert response.status_code == 400
        assert "budget" in response.json()["detail"].lower()
        assert client.get("/api/restocking-orders").json() == []

    def test_restocking_order_unknown_sku(self, client):
        """Test that an unknown SKU is rejected."""
        response = client.post("/api/restocking-orders", json={
            "budget": 10000,
            "items": [{"sku": "NOPE-999", "quantity": 1}],
        })
        assert response.status_code == 400
        assert "NOPE-999" in response.json()["detail"]

    @pytest.mark.parametrize("quantity", [0, -5])
    def test_restocking_order_non_positive_quantity(self, client, quantity):
        """Test that zero or negative quantities are rejected."""
        response = client.post("/api/restocking-orders", json={
            "budget": 10000,
            "items": [{"sku": "WDG-001", "quantity": quantity}],
        })
        assert response.status_code == 400

    def test_restocking_order_duplicate_sku(self, client):
        """Test that the same SKU cannot appear twice in one order."""
        response = client.post("/api/restocking-orders", json={
            "budget": 10000,
            "items": [{"sku": "WDG-001", "quantity": 1}, {"sku": "WDG-001", "quantity": 2}],
        })
        assert response.status_code == 400
        assert "duplicate" in response.json()["detail"].lower()

    def test_restocking_order_empty_items(self, client):
        """Test that an order without items is rejected."""
        response = client.post("/api/restocking-orders", json={"budget": 10000, "items": []})
        assert response.status_code == 400

    def test_restocking_order_missing_budget(self, client):
        """Test that a request without a budget fails validation."""
        response = client.post("/api/restocking-orders", json={
            "items": [{"sku": "WDG-001", "quantity": 1}],
        })
        assert response.status_code == 422

    def test_get_restocking_orders_newest_first(self, client):
        """Test that submitted orders are listed newest first."""
        for sku in ["WDG-001", "GSK-203"]:
            response = client.post("/api/restocking-orders", json={
                "budget": 10000,
                "items": [{"sku": sku, "quantity": 1}],
            })
            assert response.status_code == 201

        data = client.get("/api/restocking-orders").json()
        assert [o["items"][0]["sku"] for o in data] == ["GSK-203", "WDG-001"]
