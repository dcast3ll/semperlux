"""Flask application for SemperLux (first delivery skeleton)."""

from __future__ import annotations

from decimal import Decimal

from flask import Flask, abort, render_template, request

import catalog
from api import api_bp, json_response


def format_usd(value: int | float) -> str:
    """Format a USD price: $40, $539,99, $1.134."""
    amount = Decimal(str(value))
    if amount == amount.to_integral_value():
        whole = f"{int(amount):,}".replace(",", ".")
        return f"${whole}"
    integer_part, decimal_part = f"{amount:,.2f}".split(".")
    return f"${integer_part.replace(',', '.')},{decimal_part}"


def create_app() -> Flask:
    app = Flask(__name__)
    app.json.ensure_ascii = False
    app.add_template_filter(format_usd, "usd")
    app.register_blueprint(api_bp)

    @app.context_processor
    def inject_manuals() -> dict[str, dict[str, str]]:
        return {"manuals": catalog.get_manuals()}

    @app.get("/")
    def index():
        categories = catalog.get_categories()
        products_by_category = {}
        for category in categories:
            items = catalog.get_products(category["slug"])
            items.sort(key=lambda product: product["sku"] != category["leader_sku"])
            products_by_category[category["slug"]] = items
        return render_template(
            "index.html",
            categories=categories,
            products_by_category=products_by_category,
        )

    @app.get("/categoria/<slug>")
    def category(slug: str):
        current = catalog.get_category(slug)
        if current is None:
            abort(404)
        leader = catalog.get_leader(current)
        products = [
            product
            for product in catalog.get_products(current["slug"])
            if product["sku"] != current["leader_sku"]
        ]
        return render_template(
            "category.html",
            category=current,
            leader=leader,
            products=products,
        )

    @app.get("/producto/<sku>")
    def product(sku: str):
        item = catalog.get_product(sku)
        if item is None:
            abort(404)
        return render_template("product.html", product=item)

    @app.errorhandler(404)
    def not_found(_error):
        if request.path == "/api" or request.path.startswith("/api/"):
            return json_response({"error": "not_found"}, 404)
        return render_template("404.html"), 404

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
