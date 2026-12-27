"""Tests for Amazon router endpoints."""

from unittest.mock import AsyncMock, patch

# -- Login --


@patch("octo_satellite.routers.amazon.amazon_session")
def test_amazon_login_success(mock_session, client):
    mock_session.login = AsyncMock(return_value=True)
    resp = client.post("/amazon/login")
    assert resp.status_code == 200
    assert resp.json()["status"] == "logged_in"


@patch("octo_satellite.routers.amazon.amazon_session")
def test_amazon_login_failure(mock_session, client):
    mock_session.login = AsyncMock(return_value=False)
    resp = client.post("/amazon/login")
    assert resp.status_code == 200
    assert resp.json()["status"] == "login_failed"


# -- Orders --


@patch("octo_satellite.routers.amazon.amazon_session")
def test_list_orders_success(mock_session, client):
    mock_session.get_orders = AsyncMock(
        return_value={
            "orders": [{"id": "111-222", "date": "2026-05-01", "total": "$25.00"}],
            "total_count": 1,
            "page": 1,
        }
    )
    resp = client.get("/amazon/orders")
    assert resp.status_code == 200
    data = resp.json()
    assert data["provider"] == "amazon"
    assert len(data["orders"]) == 1


@patch("octo_satellite.routers.amazon.amazon_session")
def test_list_orders_expired(mock_session, client):
    mock_session.get_orders = AsyncMock(return_value={"orders": [], "total_count": 0, "page": 1})
    resp = client.get("/amazon/orders")
    assert resp.status_code == 401


# -- Order Detail --


@patch("octo_satellite.routers.amazon.amazon_session")
def test_get_order_success(mock_session, client):
    mock_session.get_order = AsyncMock(return_value={"id": "111-222", "items": []})
    resp = client.get("/amazon/orders/111-222")
    assert resp.status_code == 200
    assert resp.json()["order"]["id"] == "111-222"


@patch("octo_satellite.routers.amazon.amazon_session")
def test_get_order_not_found(mock_session, client):
    mock_session.get_order = AsyncMock(return_value=None)
    resp = client.get("/amazon/orders/111-222")
    assert resp.status_code == 404


# -- Kindle --


@patch("octo_satellite.routers.amazon.amazon_session")
def test_kindle_books_success(mock_session, client):
    mock_session.get_kindle_books = AsyncMock(
        return_value={"error": None, "books": [{"asin": "B00B6U63ZE", "title": "T", "author": "A"}]}
    )
    resp = client.get("/amazon/kindle/books")
    assert resp.status_code == 200
    assert resp.json()["books"][0]["asin"] == "B00B6U63ZE"


@patch("octo_satellite.routers.amazon.amazon_session")
def test_kindle_books_expired(mock_session, client):
    mock_session.get_kindle_books = AsyncMock(
        return_value={"error": "not_authenticated", "books": []}
    )
    assert client.get("/amazon/kindle/books").status_code == 401


@patch("octo_satellite.routers.amazon.amazon_session")
def test_kindle_highlights_success(mock_session, client):
    mock_session.get_kindle_highlights = AsyncMock(
        return_value={
            "error": None,
            "asin": "B00B6U63ZE",
            "title": "T",
            "author": "A",
            "highlights": [{"color": "yellow", "location": "150", "text": "x", "note": None}],
        }
    )
    resp = client.get("/amazon/kindle/books/B00B6U63ZE/highlights")
    assert resp.status_code == 200
    data = resp.json()
    assert "error" not in data
    assert data["highlights"][0]["location"] == "150"


@patch("octo_satellite.routers.amazon.amazon_session")
def test_kindle_highlights_not_found(mock_session, client):
    mock_session.get_kindle_highlights = AsyncMock(
        return_value={"error": "not_found", "asin": "X", "highlights": []}
    )
    assert client.get("/amazon/kindle/books/X/highlights").status_code == 404


@patch("octo_satellite.routers.amazon.amazon_session")
def test_kindle_highlights_expired(mock_session, client):
    mock_session.get_kindle_highlights = AsyncMock(
        return_value={"error": "not_authenticated", "asin": "X", "highlights": []}
    )
    assert client.get("/amazon/kindle/books/X/highlights").status_code == 401


# -- Cart --


@patch("octo_satellite.routers.amazon.amazon_session")
def test_get_cart_success(mock_session, client):
    mock_session.get_cart = AsyncMock(return_value={"items": [], "subtotal": "$0.00"})
    resp = client.get("/amazon/cart")
    assert resp.status_code == 200
    assert resp.json()["provider"] == "amazon"


@patch("octo_satellite.routers.amazon.amazon_session")
def test_get_cart_expired(mock_session, client):
    mock_session.get_cart = AsyncMock(return_value={"error": "not_authenticated"})
    resp = client.get("/amazon/cart")
    assert resp.status_code == 401


@patch("octo_satellite.routers.amazon.amazon_session")
def test_add_to_cart_success(mock_session, client):
    mock_session.add_to_cart = AsyncMock(return_value={"success": True})
    resp = client.post("/amazon/cart?asin=B0TEST123")
    assert resp.status_code == 200
    assert resp.json()["success"] is True


@patch("octo_satellite.routers.amazon.amazon_session")
def test_add_to_cart_failure(mock_session, client):
    mock_session.add_to_cart = AsyncMock(return_value={"success": False, "error": "unavailable"})
    resp = client.post("/amazon/cart?asin=B0TEST123")
    assert resp.status_code == 200
    assert resp.json()["success"] is False


@patch("octo_satellite.routers.amazon.amazon_session")
def test_remove_from_cart_success(mock_session, client):
    mock_session.remove_from_cart = AsyncMock(return_value={"success": True})
    resp = client.delete("/amazon/cart/item123")
    assert resp.status_code == 200


@patch("octo_satellite.routers.amazon.amazon_session")
def test_remove_from_cart_not_found(mock_session, client):
    mock_session.remove_from_cart = AsyncMock(
        return_value={"success": False, "error": "item_not_found"}
    )
    resp = client.delete("/amazon/cart/item123")
    assert resp.status_code == 404


# -- Search --


@patch("octo_satellite.routers.amazon.amazon_session")
def test_search_success(mock_session, client):
    mock_session.search = AsyncMock(return_value={"products": [{"title": "Widget"}], "total": 1})
    resp = client.get("/amazon/search?q=widget")
    assert resp.status_code == 200
    assert resp.json()["provider"] == "amazon"


@patch("octo_satellite.routers.amazon.amazon_session")
def test_search_expired(mock_session, client):
    mock_session.search = AsyncMock(return_value={"error": "not_authenticated"})
    resp = client.get("/amazon/search?q=widget")
    assert resp.status_code == 401


# -- Product Detail --


@patch("octo_satellite.routers.amazon.amazon_session")
def test_get_product_success(mock_session, client):
    mock_session.get_product = AsyncMock(
        return_value={"asin": "B0TEST", "title": "Widget", "price": "$9.99"}
    )
    resp = client.get("/amazon/items/B0TEST")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Widget"


@patch("octo_satellite.routers.amazon.amazon_session")
def test_get_product_not_found(mock_session, client):
    mock_session.get_product = AsyncMock(return_value=None)
    resp = client.get("/amazon/items/B0TEST")
    assert resp.status_code == 404
