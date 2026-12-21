#!/usr/bin/env python3
"""Generate data/products.json from the source CSV and editorial data.

Inputs (all under data/):
  - source/catalogo-distribuidor-completo-77851744.csv  (raw distributor data)
  - categories.json  (slug, display name, source category, need, leader)
  - editorial.json   (manual overrides, e.g. the temporary Aqara kit SKU)

The output is deterministic and every dataset invariant is validated; the
script exits non-zero when something is off.
"""

from __future__ import annotations

import csv
import json
import sys
import unicodedata
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SOURCE_CSV = DATA_DIR / "source" / "catalogo-distribuidor-completo-77851744.csv"
CATEGORIES_PATH = DATA_DIR / "categories.json"
EDITORIAL_PATH = DATA_DIR / "editorial.json"
OUTPUT_PATH = DATA_DIR / "products.json"

CSV_COLUMNS = [
    "categoria",
    "sku",
    "marca",
    "modelo",
    "precio_usd",
    "imagen_url",
    "features",
]
EXPECTED_CATEGORY_COUNTS = {
    "mini-ups-dc": 4,
    "estacion-portatil": 5,
    "bombillo-recargable": 3,
    "bombillo-smart-rgb": 3,
}
ALLOWED_OVERRIDE_KEYS = {"sku", "note", "data_status"}

# Reviewed orthography fixes for features_display (accents only).
# The MINI-* and EST-* rows come from the distributor without accents; the
# BOM-* rows already include them and need no changes. Raw `features` stays
# untouched: numbers, warnings and wording never change, only accents.
ACCENT_FIXES: dict[str, tuple[tuple[str, str], ...]] = {
    "MINI-001": (
        ("segun", "según"),
        ("Bateria", "Batería"),
        ("mas economico", "más económico"),
    ),
    "MINI-002": (("Bateria", "Batería"),),
    "MINI-003": (("Bateria", "Batería"),),
    "MINI-004": (("Bateria", "Batería"),),
    "EST-001": (("Bateria", "Batería"),),
    "EST-002": (("Bateria", "Batería"), ("Version", "Versión")),
    "EST-003": (("Bateria", "Batería"),),
    "EST-004": (("Bateria", "Batería"), ("inalambrica", "inalámbrica")),
    "EST-005": (("Bateria", "Batería"), ("inalambrica", "inalámbrica")),
}


class BuildError(Exception):
    """Raised when the dataset breaks an invariant."""


def _rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def load_json(path: Path) -> dict[str, Any]:
    try:
        with path.open(encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError as exc:
        raise BuildError(f"No existe {_rel(path)}") from exc
    except json.JSONDecodeError as exc:
        raise BuildError(f"JSON inválido en {_rel(path)}: {exc}") from exc
    if not isinstance(data, dict):
        raise BuildError(f"{_rel(path)} debe contener un objeto JSON")
    return data


def load_source_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise BuildError(f"No existe el CSV de origen: {_rel(path)}")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != CSV_COLUMNS:
            raise BuildError(
                f"Columnas del CSV inesperadas: {reader.fieldnames!r}; "
                f"se esperaban {CSV_COLUMNS!r}"
            )
        rows: list[dict[str, str]] = []
        for line_number, row in enumerate(reader, start=2):
            cleaned = {key: (value or "").strip() for key, value in row.items()}
            missing = [key for key in CSV_COLUMNS if not cleaned[key]]
            if missing:
                raise BuildError(
                    f"Fila {line_number} del CSV con campos vacíos: {', '.join(missing)}"
                )
            rows.append(cleaned)
    if not rows:
        raise BuildError("El CSV de origen está vacío")
    return rows


def parse_price(raw: str, sku: str) -> int | float:
    try:
        value = Decimal(raw)
    except InvalidOperation as exc:
        raise BuildError(f"Precio inválido para {sku}: {raw!r}") from exc
    if value <= 0:
        raise BuildError(f"Precio no positivo para {sku}: {raw!r}")
    if value == value.to_integral_value():
        return int(value)
    return float(value)


def validate_categories(
    doc: dict[str, Any], source_categories: set[str]
) -> list[dict[str, Any]]:
    if doc.get("schema_version") != 1:
        raise BuildError("data/categories.json: schema_version debe ser 1")
    categories = doc.get("categories")
    if not isinstance(categories, list) or not categories:
        raise BuildError("data/categories.json: falta el arreglo categories")

    seen_slugs: set[str] = set()
    seen_source: set[str] = set()
    seen_leaders: set[str] = set()
    for category in categories:
        if not isinstance(category, dict):
            raise BuildError("data/categories.json: cada categoría debe ser un objeto")
        for field in ("slug", "name", "source_category", "need_title", "leader_sku"):
            value = category.get(field)
            if not isinstance(value, str) or not value.strip():
                raise BuildError(
                    f"data/categories.json: campo {field!r} vacío o inválido en {category!r}"
                )
        slug = category["slug"]
        if slug in seen_slugs:
            raise BuildError(f"data/categories.json: slug duplicado {slug!r}")
        seen_slugs.add(slug)
        source_category = category["source_category"]
        if source_category in seen_source:
            raise BuildError(
                f"data/categories.json: source_category duplicado {source_category!r}"
            )
        seen_source.add(source_category)
        leader_sku = category["leader_sku"]
        if leader_sku in seen_leaders:
            raise BuildError(f"data/categories.json: leader_sku duplicado {leader_sku!r}")
        seen_leaders.add(leader_sku)

    if seen_source != source_categories:
        missing = sorted(source_categories - seen_source)
        extra = sorted(seen_source - source_categories)
        raise BuildError(
            "data/categories.json no cubre las categorías del CSV "
            f"(faltan: {missing}, sobran: {extra})"
        )
    if sorted(seen_slugs) != sorted(EXPECTED_CATEGORY_COUNTS):
        raise BuildError(
            f"data/categories.json: slugs inesperados {sorted(seen_slugs)!r}"
        )
    return categories


def validate_editorial(
    doc: dict[str, Any], source_skus: set[str]
) -> dict[str, dict[str, str]]:
    if doc.get("schema_version") != 1:
        raise BuildError("data/editorial.json: schema_version debe ser 1")
    overrides = doc.get("overrides", {})
    if not isinstance(overrides, dict):
        raise BuildError("data/editorial.json: overrides debe ser un objeto")
    for source_sku, override in overrides.items():
        if source_sku not in source_skus:
            raise BuildError(
                f"data/editorial.json: override para SKU inexistente {source_sku!r}"
            )
        if not isinstance(override, dict):
            raise BuildError(
                f"data/editorial.json: override inválido para {source_sku!r}"
            )
        unknown = set(override) - ALLOWED_OVERRIDE_KEYS
        if unknown:
            raise BuildError(
                f"data/editorial.json: claves no permitidas para {source_sku!r}: "
                f"{sorted(unknown)!r}"
            )
        for key, value in override.items():
            if not isinstance(value, str) or not value.strip():
                raise BuildError(
                    f"data/editorial.json: valor inválido en {source_sku!r}.{key}"
                )
    return overrides


def _fold(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text)
    without_marks = "".join(
        char for char in decomposed if unicodedata.category(char) != "Mn"
    )
    return without_marks.casefold()


def build_features_display(source_sku: str, features: str) -> str:
    display = features
    for old, new in ACCENT_FIXES.get(source_sku, ()):
        if old not in display:
            raise BuildError(
                f"Corrección de tildes no aplicable en {source_sku}: no aparece {old!r}"
            )
        display = display.replace(old, new)
    if _fold(display) != _fold(features):
        raise BuildError(
            f"features_display de {source_sku} cambia algo más que tildes o mayúsculas"
        )
    return display


def build_products(
    rows: list[dict[str, str]],
    categories: list[dict[str, Any]],
    overrides: dict[str, dict[str, str]],
) -> list[dict[str, Any]]:
    category_by_source = {
        category["source_category"]: category for category in categories
    }
    leader_skus = {category["leader_sku"] for category in categories}
    products: list[dict[str, Any]] = []

    for row in rows:
        source_sku = row["sku"]
        category = category_by_source.get(row["categoria"])
        if category is None:
            raise BuildError(
                f"Categoría del CSV sin mapear: {row['categoria']!r} ({source_sku})"
            )
        override = overrides.get(source_sku, {})
        commercial_sku = override.get("sku", source_sku)
        product: dict[str, Any] = {
            "sku": commercial_sku,
            "source_sku": source_sku,
            "category_slug": category["slug"],
            "category_name": category["name"],
            "brand": row["marca"],
            "model": row["modelo"],
            "price_usd": parse_price(row["precio_usd"], source_sku),
            "image_url": row["imagen_url"],
            "features": row["features"],
            "features_display": build_features_display(source_sku, row["features"]),
            "is_leader": commercial_sku in leader_skus,
        }
        for key in ("note", "data_status"):
            if key in override:
                product[key] = override[key]
        products.append(product)
    return products


def validate_products(
    products: list[dict[str, Any]], categories: list[dict[str, Any]]
) -> None:
    expected_total = sum(EXPECTED_CATEGORY_COUNTS.values())
    if len(products) != expected_total:
        raise BuildError(
            f"Se esperaban {expected_total} productos, hay {len(products)}"
        )

    skus = [product["sku"] for product in products]
    if len(set(skus)) != len(skus):
        duplicates = sorted({sku for sku in skus if skus.count(sku) > 1})
        raise BuildError(f"SKU comerciales duplicados: {duplicates}")
    source_skus = [product["source_sku"] for product in products]
    if len(set(source_skus)) != len(source_skus):
        duplicates = sorted(
            {sku for sku in source_skus if source_skus.count(sku) > 1}
        )
        raise BuildError(f"source_sku duplicados: {duplicates}")

    leader_skus = {category["leader_sku"] for category in categories}
    counts: dict[str, int] = {}
    for product in products:
        slug = product["category_slug"]
        counts[slug] = counts.get(slug, 0) + 1
        for field in (
            "category_slug",
            "category_name",
            "brand",
            "model",
            "image_url",
            "features",
            "features_display",
        ):
            value = product.get(field)
            if not isinstance(value, str) or not value.strip():
                raise BuildError(f"Campo {field!r} vacío en {product['sku']}")
        price = product.get("price_usd")
        if isinstance(price, bool) or not isinstance(price, (int, float)) or price <= 0:
            raise BuildError(f"price_usd inválido en {product['sku']}: {price!r}")
        if not product["image_url"].startswith(("http://", "https://")):
            raise BuildError(f"image_url inválida en {product['sku']}")
        if product["is_leader"] != (product["sku"] in leader_skus):
            raise BuildError(f"Marca is_leader incoherente en {product['sku']}")
    if counts != EXPECTED_CATEGORY_COUNTS:
        raise BuildError(
            f"Conteos por categoría inesperados: {counts!r}; "
            f"se esperaban {EXPECTED_CATEGORY_COUNTS!r}"
        )

    by_sku = {product["sku"]: product for product in products}
    leaders = [product for product in products if product["is_leader"]]
    if len(leaders) != len(categories):
        raise BuildError(
            f"Se esperaban {len(categories)} líderes, hay {len(leaders)}"
        )
    for category in categories:
        leader = by_sku.get(category["leader_sku"])
        if leader is None:
            raise BuildError(
                f"No existe el líder {category['leader_sku']!r} de {category['slug']}"
            )
        if leader["category_slug"] != category["slug"]:
            raise BuildError(
                f"El líder {category['leader_sku']!r} no pertenece a {category['slug']}"
            )


def serialize(products: list[dict[str, Any]]) -> str:
    payload = {
        "schema_version": 1,
        "source": SOURCE_CSV.name,
        "products": products,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def build() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    rows = load_source_rows(SOURCE_CSV)
    categories_doc = load_json(CATEGORIES_PATH)
    editorial_doc = load_json(EDITORIAL_PATH)
    categories = validate_categories(
        categories_doc, {row["categoria"] for row in rows}
    )
    overrides = validate_editorial(editorial_doc, {row["sku"] for row in rows})
    products = build_products(rows, categories, overrides)
    validate_products(products, categories)
    return products, categories


def main() -> int:
    try:
        products, categories = build()
        OUTPUT_PATH.write_text(serialize(products), encoding="utf-8", newline="\n")
    except BuildError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    counts: dict[str, int] = {}
    for product in products:
        slug = product["category_slug"]
        counts[slug] = counts.get(slug, 0) + 1
    leaders = sum(1 for product in products if product["is_leader"])
    print(
        f"OK: {len(products)} productos, {len(categories)} categorías, {leaders} líderes"
    )
    for category in categories:
        print(
            f"  {category['slug']}: {counts[category['slug']]} productos, "
            f"líder {category['leader_sku']}"
        )
    print(f"-> {_rel(OUTPUT_PATH)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
