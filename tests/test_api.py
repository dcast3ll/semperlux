"""Read-only JSON API contract tests (T7)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

import app as app_module

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

EXPECTED_SLUGS = [
    "mini-ups-dc",
    "estacion-portatil",
    "bombillo-recargable",
    "bombillo-smart-rgb",
]
EXPECTED_COUNTS = {
    "mini-ups-dc": 4,
    "estacion-portatil": 5,
    "bombillo-recargable": 3,
    "bombillo-smart-rgb": 3,
}
EXPECTED_LEADERS = {
    "mini-ups-dc": "MINI-001",
    "estacion-portatil": "EST-001",
    "bombillo-recargable": "BOM-REC-001",
    "bombillo-smart-rgb": "BOM-SMT-001-KIT",
}


def read_json(name: str):
    with (DATA / name).open(encoding="utf-8") as handle:
        return json.load(handle)


@pytest.fixture(scope="module")
def products():
    return read_json("products.json")["products"]


@pytest.fixture(scope="module")
def categories():
    return read_json("categories.json")["categories"]


@pytest.fixture()
def client():
    app_module.app.config.update(TESTING=True)
    return app_module.app.test_client()


def assert_json_response(response, status: int = 200):
    assert response.status_code == status
    assert response.content_type == "application/json; charset=utf-8"


def test_categories_contract(client, categories, products):
    response = client.get("/api/categories")
    assert_json_response(response)
    # UTF-8 is sent raw (not escaped) so accents travel as-is.
    assert "Estación portátil" in response.get_data(as_text=True)

    payload = response.get_json()
    assert set(payload) == {"categories"}
    items = payload["categories"]
    assert [item["slug"] for item in items] == EXPECTED_SLUGS

    by_sku = {product["sku"]: product for product in products}
    for item, source_category in zip(items, categories):
        assert set(item) == {
            "slug",
            "name",
            "need_title",
            "leader_sku",
            "leader",
            "product_count",
        }
        assert item["slug"] == source_category["slug"]
        assert item["name"] == source_category["name"]
        assert item["need_title"] == source_category["need_title"]
        assert item["leader_sku"] == EXPECTED_LEADERS[item["slug"]]
        assert item["product_count"] == EXPECTED_COUNTS[item["slug"]]

        leader = by_sku[item["leader_sku"]]
        assert item["leader"] == {
            "sku": leader["sku"],
            "brand": leader["brand"],
            "model": leader["model"],
            "price_usd": leader["price_usd"],
        }


def test_category_detail_lists_leader_first(client, categories, products):
    by_sku = {product["sku"]: product for product in products}
    for category in categories:
        slug = category["slug"]
        response = client.get(f"/api/categories/{slug}")
        assert_json_response(response)
        payload = response.get_json()

        assert payload["slug"] == slug
        assert payload["name"] == category["name"]
        assert payload["need_title"] == category["need_title"]
        assert payload["leader_sku"] == EXPECTED_LEADERS[slug]
        leader = by_sku[payload["leader_sku"]]
        assert payload["leader"] == {
            "sku": leader["sku"],
            "brand": leader["brand"],
            "model": leader["model"],
            "price_usd": leader["price_usd"],
        }

        expected_products = [leader] + [
            product
            for product in products
            if product["category_slug"] == slug and product["sku"] != leader["sku"]
        ]
        assert payload["products"] == expected_products
        assert len(payload["products"]) == EXPECTED_COUNTS[slug]
        assert payload["products"][0]["sku"] == category["leader_sku"]


def test_products_listing_and_detail(client, products):
    response = client.get("/api/products")
    assert_json_response(response)
    assert response.get_json() == {"products": products}
    assert len(response.get_json()["products"]) == 15

    by_sku = {product["sku"]: product for product in products}
    for sku in ("MINI-001", "EST-003", "BOM-REC-002", "BOM-SMT-001-KIT"):
        response = client.get(f"/api/products/{sku}")
        assert_json_response(response)
        assert response.get_json() == by_sku[sku]

    kit = client.get("/api/products/BOM-SMT-001-KIT").get_json()
    assert kit["note"] == "Se vende como kit con hub."
    assert kit["data_status"] == "temporary"
    assert kit["source_sku"] == "BOM-SMT-001"


def test_api_unknown_resources_return_json_404(client):
    for path in (
        "/api/categories/no-existe",
        "/api/products/NO-EXISTE",
        "/api/products/BOM-SMT-001",
        "/api/ruta-inexistente",
    ):
        response = client.get(path)
        assert_json_response(response, 404)
        assert response.get_json() == {"error": "not_found"}

    # HTML routes keep their Spanish 404 page.
    html_response = client.get("/ruta-inexistente")
    assert html_response.status_code == 404
    assert html_response.mimetype == "text/html"
    assert "No encontramos esta página" in html_response.get_data(as_text=True)


def test_api_endpoints_are_read_only(client):
    for path in ("/api/categories", "/api/products", "/api/products/MINI-001"):
        response = client.post(path)
        assert response.status_code == 405, path
