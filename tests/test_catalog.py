"""Data access layer tests (catalog.py)."""

from __future__ import annotations

import catalog

EXPECTED_SLUGS = [
    "mini-ups-dc",
    "estacion-portatil",
    "bombillo-recargable",
    "bombillo-smart-rgb",
]


def test_get_categories_returns_home_order():
    categories = catalog.get_categories()
    assert [category["slug"] for category in categories] == EXPECTED_SLUGS
    assert [category["need_title"] for category in categories] == [
        "Siga conectado en todo momento",
        "Mantenga sus equipos con energía",
        "Ilumine su hogar cuando lo necesite",
        "Disfrute de luz inteligente en su hogar",
    ]


def test_get_category_by_slug():
    category = catalog.get_category("estacion-portatil")
    assert category is not None
    assert category["name"] == "Estación portátil"
    assert category["leader_sku"] == "EST-001"
    assert catalog.get_category("no-existe") is None


def test_get_products_all_and_by_category():
    assert len(catalog.get_products()) == 15
    counts = {
        slug: len(catalog.get_products(slug))
        for slug in EXPECTED_SLUGS
    }
    assert counts == {
        "mini-ups-dc": 4,
        "estacion-portatil": 5,
        "bombillo-recargable": 3,
        "bombillo-smart-rgb": 3,
    }
    assert catalog.get_products("no-existe") == []


def test_get_product_by_sku_including_kit():
    product = catalog.get_product("MINI-001")
    assert product is not None
    assert product["brand"] == "OLAX"
    assert product["model"] == "D8 PRO"
    kit = catalog.get_product("BOM-SMT-001-KIT")
    assert kit is not None
    assert kit["source_sku"] == "BOM-SMT-001"
    assert kit["note"] == "Se vende como kit con hub."
    assert catalog.get_product("BOM-SMT-001") is None
    assert catalog.get_product("NO-EXISTE") is None


def test_get_leader_for_each_category():
    for category in catalog.get_categories():
        leader = catalog.get_leader(category)
        assert leader["sku"] == category["leader_sku"]
        assert leader["category_slug"] == category["slug"]
        assert leader["is_leader"] is True


def test_get_manuals_copy():
    manuals = catalog.get_manuals()
    assert manuals["body"] == (
        "Todos los productos vienen con manual escrito y en video, "
        "explicados para que cualquiera los instale sin ayuda."
    )
    assert manuals["title"]
