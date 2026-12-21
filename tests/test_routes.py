"""Route, template and stylesheet tests."""

from __future__ import annotations

import pytest

import app as app_module

EXPECTED_NEED_ENTRIES = [
    ("/categoria/mini-ups-dc", "Mini UPS DC", "No me quedo sin internet"),
    ("/categoria/estacion-portatil", "Estación portátil", "No se me daña la nevera"),
    ("/categoria/bombillo-recargable", "Bombillo recargable", "No me quedo a oscuras"),
    (
        "/categoria/bombillo-smart-rgb",
        "Bombillo smart RGB",
        "Quiero luz inteligente que aguante los cortes",
    ),
]

MANUALS_BODY = (
    "Todos los productos vienen con manual escrito y en video, "
    "explicados para que cualquiera los instale sin ayuda."
)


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


def test_home_shows_four_need_entries_in_order(client):
    html = client.get("/").get_data(as_text=True)
    assert html.count('class="need-card-link"') == 4
    assert html.count('class="need-card"') == 4
    assert '<h1 class="visually-hidden">SemperLux</h1>' in html
    assert '<nav class="needs-nav" aria-label="Necesidades">' in html

    positions = []
    for href, category_name, title in EXPECTED_NEED_ENTRIES:
        assert f'href="{href}"' in html
        assert f'<p class="need-card-category">{category_name}</p>' in html
        assert f'<h2 class="need-card-title">{title}</h2>' in html
        positions.append(html.index(f'href="{href}"'))
    assert positions == sorted(positions)

    # The home enters by need, not by product: no product names or catalog.
    for product_hint in ("D8 PRO", "RIVER 2 Max", "DELTA 2", "Aqara", "EB3A"):
        assert product_hint not in html


def test_home_need_entries_link_to_existing_categories(client):
    for href, _, _ in EXPECTED_NEED_ENTRIES:
        response = client.get(href)
        assert response.status_code == 200, href


def test_manuals_block_is_visible_on_all_pages(client):
    for path in ("/", "/categoria/mini-ups-dc", "/producto/MINI-001"):
        response = client.get(path)
        assert response.status_code == 200, path
        html = response.get_data(as_text=True)
        assert "Manuales incluidos" in html
        assert MANUALS_BODY in html
        assert 'class="manuals-band"' in html
        band = html.split('class="manuals-band"', 1)[1].split("</section>", 1)[0]
        assert "<a " not in band
        assert "<details" not in html
        assert "<dialog" not in html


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
    for selector in (
        ".needs-list",
        ".need-card-link",
        ".need-card",
        ".need-card-title",
        ".manuals-band",
        ".visually-hidden",
    ):
        assert selector in css
    assert "@media (min-width: 48rem)" in css
    # No Tailwind, generated CSS markers or universal resets.
    assert "tailwind" not in css.lower()
    assert "* {" not in css


def test_usd_filter_formats_spanish_style():
    assert app_module.format_usd(40) == "$40"
    assert app_module.format_usd(6) == "$6"
    assert app_module.format_usd(539.99) == "$539,99"
    assert app_module.format_usd(21.99) == "$21,99"
    assert app_module.format_usd(1134) == "$1.134"
    assert app_module.format_usd(1134.5) == "$1.134,50"


def test_sentence_case_filter_only_capitalizes_first_letter():
    assert app_module.sentence_case("no me quedo sin internet") == "No me quedo sin internet"
    assert (
        app_module.sentence_case("quiero luz inteligente que aguante los cortes")
        == "Quiero luz inteligente que aguante los cortes"
    )
    assert app_module.sentence_case("") == ""
