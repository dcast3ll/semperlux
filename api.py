"""Read-only JSON API for the SemperLux catalog."""

from __future__ import annotations

from typing import Any

from flask import Blueprint, jsonify

import catalog

api_bp = Blueprint("api", __name__, url_prefix="/api")


def json_response(payload: dict[str, Any], status: int = 200):
    """Return a JSON response with an explicit UTF-8 content type."""
    response = jsonify(payload)
    response.status_code = status
    response.headers["Content-Type"] = "application/json; charset=utf-8"
    return response


def _leader_summary(product: dict[str, Any]) -> dict[str, Any]:
    return {
        "sku": product["sku"],
        "brand": product["brand"],
        "model": product["model"],
        "price_usd": product["price_usd"],
    }


def _category_summary(category: dict[str, Any]) -> dict[str, Any]:
    return {
        "slug": category["slug"],
        "name": category["name"],
        "need_title": category["need_title"],
        "leader_sku": category["leader_sku"],
        "leader": _leader_summary(catalog.get_leader(category)),
        "product_count": len(catalog.get_products(category["slug"])),
    }


@api_bp.get("/categories")
def list_categories():
    return json_response(
        {"categories": [_category_summary(category) for category in catalog.get_categories()]}
    )


@api_bp.get("/categories/<slug>")
def get_category(slug: str):
    category = catalog.get_category(slug)
    if category is None:
        return json_response({"error": "not_found"}, 404)
    leader = catalog.get_leader(category)
    products = catalog.get_products(slug)
    ordered_products = [leader, *[item for item in products if item["sku"] != leader["sku"]]]
    return json_response(
        {
            "slug": category["slug"],
            "name": category["name"],
            "need_title": category["need_title"],
            "leader_sku": category["leader_sku"],
            "leader": _leader_summary(leader),
            "products": ordered_products,
        }
    )


@api_bp.get("/products")
def list_products():
    return json_response({"products": catalog.get_products()})


@api_bp.get("/products/<sku>")
def get_product(sku: str):
    product = catalog.get_product(sku)
    if product is None:
        return json_response({"error": "not_found"}, 404)
    return json_response(product)
