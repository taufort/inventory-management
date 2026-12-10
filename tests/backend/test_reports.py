"""
Tests for reports API endpoints (quarterly performance, monthly trends).
"""
import pytest


def _orders(client, query=""):
    return client.get(f"/api/orders{query}").json()


class TestReportsEndpoints:
    """Test suite for reports endpoints."""

    def test_get_quarterly_reports(self, client):
        """Test getting quarterly reports without filters."""
        response = client.get("/api/reports/quarterly")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

        for quarter in data:
            assert "quarter" in quarter
            assert isinstance(quarter["total_orders"], int)
            assert isinstance(quarter["total_revenue"], (int, float))
            assert isinstance(quarter["avg_order_value"], (int, float))
            assert isinstance(quarter["fulfillment_rate"], (int, float))
            assert 0 <= quarter["fulfillment_rate"] <= 100

    def test_get_monthly_trends(self, client):
        """Test getting monthly trends without filters."""
        response = client.get("/api/reports/monthly-trends")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

        months = [m["month"] for m in data]
        assert months == sorted(months)
        for month in data:
            assert isinstance(month["order_count"], int)
            assert isinstance(month["revenue"], (int, float))

    def test_quarterly_totals_match_orders(self, client):
        """Test that quarterly totals add up to all orders."""
        all_orders = _orders(client)
        data = client.get("/api/reports/quarterly").json()

        assert sum(q["total_orders"] for q in data) == len(all_orders)
        assert abs(
            sum(q["total_revenue"] for q in data) - sum(o["total_value"] for o in all_orders)
        ) < 0.01

    @pytest.mark.parametrize("query", [
        "?warehouse=Tokyo",
        "?category=sensors",
        "?status=delivered",
        "?month=2025-03",
        "?month=Q2-2025",
        "?warehouse=London&category=actuators&status=shipped",
    ])
    def test_monthly_trends_respect_filters(self, client, query):
        """Test that monthly trends only count orders matching the filters."""
        filtered_orders = _orders(client, query)
        data = client.get(f"/api/reports/monthly-trends{query}").json()

        assert sum(m["order_count"] for m in data) == len(filtered_orders)
        assert abs(
            sum(m["revenue"] for m in data) - sum(o["total_value"] for o in filtered_orders)
        ) < 0.01

    @pytest.mark.parametrize("query", [
        "?warehouse=San Francisco",
        "?category=power supplies",
        "?status=processing",
        "?month=2025-07",
        "?warehouse=Tokyo&month=Q1-2025",
    ])
    def test_quarterly_reports_respect_filters(self, client, query):
        """Test that quarterly reports only count orders matching the filters."""
        filtered_orders = _orders(client, query)
        data = client.get(f"/api/reports/quarterly{query}").json()

        assert sum(q["total_orders"] for q in data) == len(filtered_orders)

    def test_monthly_trends_month_filter_returns_single_month(self, client):
        """Test that a month filter narrows trends to that month."""
        data = client.get("/api/reports/monthly-trends?month=2025-05").json()
        assert [m["month"] for m in data] == ["2025-05"]

    def test_quarterly_reports_quarter_filter_returns_single_quarter(self, client):
        """Test that a quarter filter narrows the report to that quarter."""
        data = client.get("/api/reports/quarterly?month=Q3-2025").json()
        assert [q["quarter"] for q in data] == ["Q3-2025"]

    def test_reports_filter_all_is_unfiltered(self, client):
        """Test that 'all' filter values return the unfiltered report."""
        unfiltered = client.get("/api/reports/monthly-trends").json()
        all_values = client.get(
            "/api/reports/monthly-trends?warehouse=all&category=all&status=all&month=all"
        ).json()
        assert all_values == unfiltered

    def test_reports_no_match_returns_empty(self, client):
        """Test that filters matching no order return empty lists."""
        query = "?warehouse=Nowhere"
        assert client.get(f"/api/reports/quarterly{query}").json() == []
        assert client.get(f"/api/reports/monthly-trends{query}").json() == []
