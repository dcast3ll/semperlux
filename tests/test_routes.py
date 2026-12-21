"""Route, template and stylesheet smoke tests for the T3 skeleton."""

from __future__ import annotations

import pytest

import app as app_module


@pytest.fixture()
def client():
    app_module.app.config.update(TESTING=True)
    return app_module.app.test_client()


def test_home_uses_base_layout(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert '<html lang="es">' in html
    assert '<meta name="viewport" content="width=device-width, initial-scale=1">' in html
    assert '/static/css/app.css' in html
    assert 'class="skip-link" href="#contenido"' in html
    assert '<header class="site-header">' in html
    assert 'class="site-brand" href="/"' in html
    assert '<main class="site-main" id="contenido">' in html
    assert '<footer class="site-footer">' in html


def test_category_and_product_routes_resolve(client):
    category = client.get("/categoria/mini-ups-dc")
    assert category.status_code == 200
    assert "Mini UPS DC" in category.get_data(as_text=True)
    assert "Mini UPS DC · SemperLux" in category.get_data(as_text=True)

    product = client.get("/producto/MINI-001")
    assert product.status_code == 200
    html = product.get_data(as_text=True)
    assert "OLAX D8 PRO" in html
    assert "OLAX D8 PRO · SemperLux" in html

    kit = client.get("/producto/BOM-SMT-001-KIT")
    assert kit.status_code == 200
    assert "Aqara LED Bulb T2 RGB CCT E27 (LB-L02D)" in kit.get_data(as_text=True)


def test_unknown_category_product_and_route_return_404(client):
    for path in ("/categoria/no-existe", "/producto/NO-EXISTE", "/ruta-inexistente"):
        response = client.get(path)
        assert response.status_code == 404, path
        html = response.get_data(as_text=True)
        assert "No encontramos esta página" in html
        assert "Volver al inicio" in html
        assert 'href="/"' in html
        assert "Página no encontrada · SemperLux" in html


def test_static_css_is_served_with_layers_and_tokens(client):
    response = client.get("/static/css/app.css")
    assert response.status_code == 200
    assert response.content_type.startswith("text/css")
    css = response.get_data(as_text=True)
    assert "@layer reset, tokens, base, layout, components, utilities;" in css
    assert css.index("@layer tokens") < css.index("@layer base") < css.index("@layer components")
    for token in (
        "--color-paper",
        "--color-brand",
        "--font-sans",
        "--text-base",
        "--space-4",
        "--content-max",
        "--gutter",
        "--section-gap",
        "--radius-md",
        "--touch-target",
    ):
        assert token in css
    # No Tailwind or generated CSS markers.
    assert "tailwind" not in css.lower()
    assert "* {" not in css


def test_usd_filter_formats_spanish_style():
    assert app_module.format_usd(40) == "$40"
    assert app_module.format_usd(6) == "$6"
    assert app_module.format_usd(539.99) == "$539,99"
    assert app_module.format_usd(21.99) == "$21,99"
    assert app_module.format_usd(1134) == "$1.134"
    assert app_module.format_usd(1134.5) == "$1.134,50"
