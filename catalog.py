"""Data access for the SemperLux catalog.

This is the only module that reads files under data/. Pages and the JSON API
go through these functions; they never open data files themselves.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent / "data"


def _read_json(filename: str) -> dict[str, Any]:
    with (DATA_DIR / filename).open(encoding="utf-8") as handle:
        return json.load(handle)


_PRODUCTS_DOC = _read_json("products.json")
_CATEGORIES_DOC = _read_json("categories.json")
_CONTENT_DOC = _read_json("content.json")

_PRODUCTS: list[dict[str, Any]] = _PRODUCTS_DOC["products"]
_CATEGORIES: list[dict[str, Any]] = _CATEGORIES_DOC["categories"]


def get_categories() -> list[dict[str, Any]]:
    """Return the four categories in home-page order."""
    return list(_CATEGORIES)


def get_category(slug: str) -> dict[str, Any] | None:
    """Return a category by slug, or None when it does not exist."""
    return next((category for category in _CATEGORIES if category["slug"] == slug), None)


def get_products(category_slug: str | None = None) -> list[dict[str, Any]]:
    """Return all products, or only those of one category (leader first)."""
    if category_slug is None:
        return list(_PRODUCTS)
    return [
        product
        for product in _PRODUCTS
        if product["category_slug"] == category_slug
    ]


def get_product(sku: str) -> dict[str, Any] | None:
    """Return a product by commercial SKU, or None when it does not exist."""
    return next((product for product in _PRODUCTS if product["sku"] == sku), None)


def get_leader(category: dict[str, Any]) -> dict[str, Any]:
    """Return the leader product of a category."""
    leader = get_product(category["leader_sku"])
    if leader is None:
        raise KeyError(f"Leader not found: {category['leader_sku']!r}")
    return leader


def get_manuals() -> dict[str, str]:
    """Return the store-level manuals block copy."""
    return dict(_CONTENT_DOC["manuals"])
