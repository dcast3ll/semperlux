"""Invariants of the generated SemperLux dataset (T2)."""

from __future__ import annotations

import json
import subprocess
import sys
import unicodedata
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
BUILD_SCRIPT = ROOT / "scripts" / "build_data.py"

EXPECTED_NEEDS = [
    ("mini-ups-dc", "Siga conectado en todo momento", "MINI-001"),
    ("estacion-portatil", "Mantenga sus equipos con energía", "EST-001"),
    ("bombillo-recargable", "Ilumine su hogar cuando lo necesite", "BOM-REC-001"),
    ("bombillo-smart-rgb", "Disfrute de luz inteligente en su hogar", "BOM-SMT-001-KIT"),
]


def read_json(name: str):
    with (DATA / name).open(encoding="utf-8") as handle:
        return json.load(handle)


@pytest.fixture(scope="module")
def payload():
    return read_json("products.json")


@pytest.fixture(scope="module")
def products(payload):
    return payload["products"]


@pytest.fixture(scope="module")
def categories():
    return read_json("categories.json")["categories"]


def fold(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(c for c in decomposed if unicodedata.category(c) != "Mn").casefold()


def test_products_count_and_category_counts(products):
    assert len(products) == 15
    counts = {}
    for product in products:
        slug = product["category_slug"]
        counts[slug] = counts.get(slug, 0) + 1
    assert counts == {
        "mini-ups-dc": 4,
        "estacion-portatil": 5,
        "bombillo-recargable": 3,
        "bombillo-smart-rgb": 3,
    }


def test_categories_order_names_and_needs(categories):
    assert [(c["slug"], c["need_title"], c["leader_sku"]) for c in categories] == EXPECTED_NEEDS
    by_slug = {c["slug"]: c["name"] for c in categories}
    assert by_slug["estacion-portatil"] == "Estación portátil"
    assert len({c["slug"] for c in categories}) == 4
    assert len({c["source_category"] for c in categories}) == 4


def test_unique_identifiers(payload, products):
    assert payload["schema_version"] == 1
    assert payload["products"] == products
    skus = [p["sku"] for p in products]
    source_skus = [p["source_sku"] for p in products]
    assert len(set(skus)) == len(skus) == 15
    assert len(set(source_skus)) == len(source_skus) == 15


def test_single_leader_per_category(products, categories):
    leaders = [p for p in products if p["is_leader"]]
    assert len(leaders) == 4
    by_sku = {p["sku"]: p for p in products}
    for category in categories:
        leader = by_sku[category["leader_sku"]]
        assert leader["is_leader"] is True
        assert leader["category_slug"] == category["slug"]


def test_aqara_kit_temporary_override(products, categories):
    by_sku = {p["sku"]: p for p in products}
    assert "BOM-SMT-001" not in by_sku
    kit = by_sku["BOM-SMT-001-KIT"]
    assert kit["source_sku"] == "BOM-SMT-001"
    assert kit["brand"] == "Aqara"
    assert kit["category_slug"] == "bombillo-smart-rgb"
    assert kit["is_leader"] is True
    assert kit["price_usd"] == 21.99
    assert kit["note"] == "Se vende como kit con hub."
    assert kit["data_status"] == "temporary"
    smart = next(c for c in categories if c["slug"] == "bombillo-smart-rgb")
    assert smart["leader_sku"] == "BOM-SMT-001-KIT"
    assert sum(1 for p in products if "note" in p) == 1
    assert sum(1 for p in products if p.get("data_status") == "temporary") == 1


def test_all_products_have_complete_fields(products):
    for product in products:
        for field in (
            "sku",
            "source_sku",
            "category_slug",
            "category_name",
            "brand",
            "model",
            "image_url",
            "features",
            "features_display",
        ):
            assert isinstance(product[field], str) and product[field].strip(), (product["sku"], field)
        assert isinstance(product["price_usd"], (int, float)) and product["price_usd"] > 0
        assert product["image_url"].startswith("https://")
        assert isinstance(product["is_leader"], bool)


def test_features_display_only_changes_accents(products):
    for product in products:
        assert fold(product["features_display"]) == fold(product["features"]), product["sku"]


def test_features_display_reviewed_corrections(products):
    by_sku = {p["sku"]: p for p in products}
    mini = by_sku["MINI-001"]["features_display"]
    assert "según distribuidores" in mini
    assert "Batería: no publicada" in mini
    assert "Modelo más económico" in mini
    assert "Versión 120V" in by_sku["EST-002"]["features_display"]
    assert "inalámbrica" in by_sku["EST-004"]["features_display"]
    assert "inalámbrica" in by_sku["EST-005"]["features_display"]
    # Rows that already had accents are left untouched.
    for sku in ("BOM-REC-001", "BOM-SMT-001-KIT", "BOM-SMT-003"):
        assert by_sku[sku]["features_display"] == by_sku[sku]["features"]


def test_manuals_content():
    content = read_json("content.json")
    assert content["schema_version"] == 1
    assert content["manuals"]["body"] == (
        "Todos los productos vienen con manual escrito y en video, "
        "explicados para que cualquiera los instale sin ayuda."
    )
    assert content["manuals"]["title"].strip()


def test_build_script_is_deterministic_and_validates():
    output = DATA / "products.json"
    before = output.read_bytes()
    first = subprocess.run(
        [sys.executable, str(BUILD_SCRIPT)],
        cwd=ROOT,
        capture_output=True,
    )
    assert first.returncode == 0, first.stderr.decode("utf-8", errors="replace")
    assert b"OK: 15 productos, 4 categor" in first.stdout
    after_first = output.read_bytes()
    second = subprocess.run(
        [sys.executable, str(BUILD_SCRIPT)],
        cwd=ROOT,
        capture_output=True,
    )
    assert second.returncode == 0
    after_second = output.read_bytes()
    assert before == after_first == after_second
