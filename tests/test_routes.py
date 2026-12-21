"""Route, template and stylesheet tests."""

from __future__ import annotations

from html import unescape

import pytest

import app as app_module
import catalog

EXPECTED_NEED_ENTRIES = [
    ("/categoria/mini-ups-dc", "Mini UPS DC", "Siga conectado en todo momento"),
    ("/categoria/estacion-portatil", "Estación portátil", "Mantenga sus equipos con energía"),
    ("/categoria/bombillo-recargable", "Bombillo recargable", "Ilumine su hogar cuando lo necesite"),
    (
        "/categoria/bombillo-smart-rgb",
        "Bombillo smart RGB",
        "Disfrute de luz inteligente en su hogar",
    ),
]

MANUALS_BODY = (
    "Todos los productos vienen con manual escrito y en video, "
    "explicados para que cualquiera los instale sin ayuda."
)

CATEGORY_EXPECTATIONS = [
    {
        "slug": "mini-ups-dc",
        "name": "Mini UPS DC",
        "leader_sku": "MINI-001",
        "leader_name": "OLAX D8 PRO",
        "leader_price": "$40",
        "note": None,
        "secondary": ["MINI-002", "MINI-003", "MINI-004"],
    },
    {
        "slug": "estacion-portatil",
        "name": "Estación portátil",
        "leader_sku": "EST-001",
        "leader_name": "EcoFlow RIVER 2 Max",
        "leader_price": "$539,99",
        "note": None,
        "secondary": ["EST-002", "EST-003", "EST-004", "EST-005"],
    },
    {
        "slug": "bombillo-recargable",
        "name": "Bombillo recargable",
        "leader_sku": "BOM-REC-001",
        "leader_name": "Aimantex Bombillo recargable 12W",
        "leader_price": "$6",
        "note": None,
        "secondary": ["BOM-REC-002", "BOM-REC-003"],
    },
    {
        "slug": "bombillo-smart-rgb",
        "name": "Bombillo smart RGB",
        "leader_sku": "BOM-SMT-001-KIT",
        "leader_name": "Aqara LED Bulb T2 RGB CCT E27 (LB-L02D)",
        "leader_price": "$21,99",
        "note": "Se vende como kit con hub.",
        "secondary": ["BOM-SMT-002", "BOM-SMT-003"],
    },
]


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

    # Needs are still the first thing on the page; products come below them.
    assert html.index('class="needs-nav"') < html.index('class="home-products"')


def test_home_need_entries_link_to_existing_categories(client):
    for href, _, _ in EXPECTED_NEED_ENTRIES:
        response = client.get(href)
        assert response.status_code == 200, href


def test_home_shows_products_grouped_by_category_in_order(client):
    html = client.get("/").get_data(as_text=True)
    assert html.count('class="home-category"') == 4

    chunks = html.split('<section class="home-category"')[1:]
    assert len(chunks) == 4
    for chunk, expected in zip(chunks, CATEGORY_EXPECTATIONS):
        chunk = chunk.split("</section>", 1)[0]
        assert (
            f'<h2 class="home-category-title" id="category-{expected["slug"]}-title">'
            in chunk
        )
        assert f'href="/categoria/{expected["slug"]}"' in chunk
        assert expected["name"] in chunk

        expected_skus = [expected["leader_sku"], *expected["secondary"]]
        assert chunk.count('class="product-card-link"') == len(expected_skus)
        positions = []
        for sku in expected_skus:
            assert f'href="/producto/{sku}"' in chunk
            positions.append(chunk.index(f'href="/producto/{sku}"'))
        assert positions == sorted(positions)


def test_home_lists_all_products_with_featured_leaders_and_lazy_images(client):
    html = client.get("/").get_data(as_text=True)
    assert html.count('class="product-card-link"') == 15
    assert html.count("product-card-leader") == 4
    assert html.count('class="product-card-badge">Destacado</span>') == 4

    segments = html.split('<a class="product-card-link"')[1:]
    assert len(segments) == 15
    cards = {}
    for segment in segments:
        segment = segment.split("</a>", 1)[0]
        href = segment.split('href="', 1)[1].split('"', 1)[0]
        cards[href.rsplit("/", 1)[1]] = segment

    assert set(cards) == {product["sku"] for product in catalog.get_products()}
    leader_skus = {expected["leader_sku"] for expected in CATEGORY_EXPECTATIONS}
    for sku, card in cards.items():
        assert 'loading="lazy"' in card
        assert 'alt="' in card
        if sku in leader_skus:
            assert "product-card-leader" in card
            assert ">Destacado</span>" in card
        else:
            assert "product-card-leader" not in card
            assert "Destacado" not in card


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


@pytest.mark.parametrize(
    "expected",
    CATEGORY_EXPECTATIONS,
    ids=[item["slug"] for item in CATEGORY_EXPECTATIONS],
)
def test_category_page_shows_leader_and_secondary_products(client, expected):
    response = client.get(f"/categoria/{expected['slug']}")
    assert response.status_code == 200
    html = response.get_data(as_text=True)

    assert f"<title>{expected['name']} · SemperLux</title>" in html
    assert f'<h1 class="page-title">{expected["name"]}</h1>' in html
    assert 'class="back-link" href="/"' in html
    assert "Volver al inicio" in html

    # One featured leader block with name, visible USD price and note if any.
    assert html.count('class="leader-link"') == 1
    leader_start = html.index('class="leader-link"')
    leader_html = html[leader_start:html.index("</section>", leader_start)]
    assert f'href="/producto/{expected["leader_sku"]}"' in leader_html
    assert expected["leader_name"] in leader_html
    assert f'class="leader-price">{expected["leader_price"]}</p>' in leader_html
    assert "Ver detalles" in leader_html
    if expected["note"]:
        assert f'class="leader-note">{expected["note"]}</p>' in leader_html
    else:
        assert 'class="leader-note"' not in html

    # Secondary products: one discreet card each, leader not repeated.
    assert html.count('class="product-card-link"') == len(expected["secondary"])
    assert html.count('class="product-card"') == len(expected["secondary"])
    product_list_html = html.split('class="product-list"', 1)[1]
    assert f'href="/producto/{expected["leader_sku"]}"' not in product_list_html
    positions = []
    for sku in expected["secondary"]:
        assert f'href="/producto/{sku}"' in product_list_html
        positions.append(product_list_html.index(f'href="/producto/{sku}"'))
    assert positions == sorted(positions)
    assert html.count(f'href="/producto/{expected["leader_sku"]}"') == 1


def test_category_images_priority_and_lazy_loading(client):
    html = client.get("/categoria/estacion-portatil").get_data(as_text=True)
    leader_start = html.index('class="leader-link"')
    leader_html = html[leader_start:html.index("</section>", leader_start)]
    assert 'alt="EcoFlow RIVER 2 Max"' in leader_html
    assert 'fetchpriority="high"' in leader_html
    assert 'loading="lazy"' not in leader_html

    product_list_html = html.split('class="product-list"', 1)[1]
    assert product_list_html.count('loading="lazy"') == 4
    for name in (
        "EcoFlow RIVER 2 Pro",
        "EcoFlow DELTA 2",
        "BLUETTI EB3A",
        "BLUETTI AC180",
    ):
        assert f'alt="{name}"' in product_list_html


def test_every_category_link_opens_its_product_page(client):
    for expected in CATEGORY_EXPECTATIONS:
        for sku in [expected["leader_sku"], *expected["secondary"]]:
            response = client.get(f"/producto/{sku}")
            assert response.status_code == 200, sku


def test_every_product_page_shows_complete_product_data(client):
    for product in catalog.get_products():
        response = client.get(f"/producto/{product['sku']}")
        assert response.status_code == 200, product["sku"]
        raw_html = response.get_data(as_text=True)
        html = unescape(raw_html)
        full_name = f"{product['brand']} {product['model']}"

        assert f"<title>{full_name} · SemperLux</title>" in html
        assert f'<h1 class="page-title">{full_name}</h1>' in html
        assert f'href="/categoria/{product["category_slug"]}"' in html
        assert f"Volver a {product['category_name']}" in html
        assert f'class="product-price">{app_module.format_usd(product["price_usd"])}</p>' in html
        assert f'class="product-image" src="{product["image_url"]}" alt="{full_name}"' in html
        assert 'fetchpriority="high"' in html
        assert "Características" in html
        assert f'class="product-features-text">{product["features_display"]}</p>' in html

        product_image = html.split('class="product-image"', 1)[1].split(">", 1)[0]
        assert 'loading="lazy"' not in product_image
        if product.get("note"):
            assert f'class="product-note">{product["note"]}</p>' in html
        else:
            assert 'class="product-note"' not in html

        # No cart, checkout or forms anywhere in the product page.
        assert "<form" not in raw_html
        for banned in ("carrito", "checkout", "comprar", "añadir al carrito"):
            assert banned not in raw_html.casefold(), (product["sku"], banned)


def test_product_page_escapes_the_long_url_without_forcing_overflow(client):
    css = client.get("/static/css/app.css").get_data(as_text=True)
    assert ".product-features-text" in css
    assert "overflow-wrap: break-word" in css
    html = client.get("/producto/MINI-003").get_data(as_text=True)
    assert "https://www.marsriva.com/Products_item_2/161.html" in html
    assert "Características" in html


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
        ".back-link",
        ".leader-link",
        ".leader-image",
        ".leader-price",
        ".leader-note",
        ".product-list",
        ".product-card-link",
        ".product-card-image",
        ".product-card-title",
        ".product-card-price",
        ".product-detail",
        ".product-image",
        ".product-summary",
        ".product-price",
        ".product-note",
        ".product-features",
        ".product-features-text",
        ".home-products",
        ".home-category-title",
        ".home-category-link",
        ".product-card-leader",
        ".product-card-badge",
    ):
        assert selector in css
    assert "@media (min-width: 48rem)" in css
    assert "aspect-ratio: 4 / 3" in css
    assert "object-fit: contain" in css
    # No Tailwind, generated CSS markers or universal resets.
    assert "tailwind" not in css.lower()
    assert "* {" not in css


def test_home_need_cards_use_category_background_images(client):
    html = client.get("/").get_data(as_text=True)
    for slug in (
        "mini-ups-dc",
        "estacion-portatil",
        "bombillo-recargable",
        "bombillo-smart-rgb",
    ):
        assert f'data-category="{slug}"' in html

    css = client.get("/static/css/app.css").get_data(as_text=True)
    assert "--gradient-card-veil" in css
    for index, slug in enumerate(
        (
            "mini-ups-dc",
            "estacion-portatil",
            "bombillo-recargable",
            "bombillo-smart-rgb",
        ),
        start=1,
    ):
        filename = f"semper_card_0{index}.jpg"
        assert f'.need-card[data-category="{slug}"]' in css
        assert f'url("../imgs/{filename}")' in css
        image = client.get(f"/static/imgs/{filename}")
        assert image.status_code == 200
        assert image.mimetype == "image/jpeg"


def test_card_boxes_include_padding_so_rows_do_not_overlap(client):
    css = client.get("/static/css/app.css").get_data(as_text=True)
    for selector in (".need-card {", ".product-card {"):
        block = css.split(selector, 1)[1].split("}", 1)[0]
        assert "box-sizing: border-box;" in block, selector


def test_usd_filter_formats_spanish_style():
    assert app_module.format_usd(40) == "$40"
    assert app_module.format_usd(6) == "$6"
    assert app_module.format_usd(539.99) == "$539,99"
    assert app_module.format_usd(21.99) == "$21,99"
    assert app_module.format_usd(1134) == "$1.134"
    assert app_module.format_usd(1134.5) == "$1.134,50"


def test_need_titles_use_positive_formal_copy(client):
    html = client.get("/").get_data(as_text=True)
    for _, _, title in EXPECTED_NEED_ENTRIES:
        assert title in html
        assert not title.casefold().startswith("no ")
        assert "nevera" not in title.casefold()
