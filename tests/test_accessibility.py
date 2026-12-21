"""Static accessibility checks for every rendered page (T8)."""

from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

import app as app_module
import catalog

ROOT = Path(__file__).resolve().parent.parent
CSS_PATH = ROOT / "static" / "css" / "app.css"

PAGE_PATHS = (
    ["/"]
    + [f"/categoria/{category['slug']}" for category in catalog.get_categories()]
    + [f"/producto/{product['sku']}" for product in catalog.get_products()]
    + ["/no-existe"]
)


class PageAudit(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.html_lang: str | None = None
        self.tags: set[str] = set()
        self.h1: list[str] = []
        self.ids: list[str] = []
        self.images: list[dict[str, str]] = []
        self.links: list[dict[str, object]] = []
        self.aria_labelledby: list[str] = []
        self.title_parts: list[str] = []
        self._in_h1 = False
        self._h1_parts: list[str] = []
        self._in_title = False
        self._link_stack: list[dict[str, object]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: (value or "") for key, value in attrs}
        self.tags.add(tag)
        if tag == "html":
            self.html_lang = values.get("lang") or None
        elif tag == "h1":
            self._in_h1 = True
            self._h1_parts = []
        elif tag == "title":
            self._in_title = True
        elif tag == "img":
            self.images.append(values)
        elif tag == "a":
            self._link_stack.append({"attrs": values, "text": []})
        if "id" in values:
            self.ids.append(values["id"])
        if "aria-labelledby" in values:
            self.aria_labelledby.extend(values["aria-labelledby"].split())

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)

    def handle_data(self, data: str) -> None:
        if self._in_h1:
            self._h1_parts.append(data)
        if self._in_title:
            self.title_parts.append(data)
        if self._link_stack:
            text = self._link_stack[-1]["text"]
            assert isinstance(text, list)
            text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "h1" and self._in_h1:
            self.h1.append(" ".join("".join(self._h1_parts).split()))
            self._in_h1 = False
        elif tag == "title":
            self._in_title = False
        elif tag == "a" and self._link_stack:
            link = self._link_stack.pop()
            text = link["text"]
            assert isinstance(text, list)
            link["text"] = " ".join("".join(text).split())
            self.links.append(link)

    @property
    def title(self) -> str:
        return " ".join("".join(self.title_parts).split())


@pytest.fixture()
def client():
    app_module.app.config.update(TESTING=True)
    return app_module.app.test_client()


@pytest.mark.parametrize("path", PAGE_PATHS)
def test_page_has_single_h1_lang_and_landmarks(client, path):
    response = client.get(path)
    expected_status = 404 if path == "/no-existe" else 200
    assert response.status_code == expected_status

    audit = PageAudit()
    audit.feed(response.get_data(as_text=True))

    assert audit.html_lang == "es"
    assert len(audit.h1) == 1 and audit.h1[0]
    assert audit.title and "SemperLux" in audit.title
    for landmark in ("header", "main", "footer"):
        assert landmark in audit.tags


@pytest.mark.parametrize("path", PAGE_PATHS)
def test_page_has_skip_link_and_unique_ids(client, path):
    audit = PageAudit()
    audit.feed(client.get(path).get_data(as_text=True))

    assert "contenido" in audit.ids
    assert len(audit.ids) == len(set(audit.ids)), f"ids duplicados en {path}"
    skip_links = [
        link
        for link in audit.links
        if "skip-link" in str(link["attrs"].get("class", "")).split()  # type: ignore[union-attr]
    ]
    assert len(skip_links) == 1
    assert skip_links[0]["attrs"]["href"] == "#contenido"  # type: ignore[index]
    assert skip_links[0]["text"]

    for referenced_id in audit.aria_labelledby:
        assert referenced_id in audit.ids, (path, referenced_id)


@pytest.mark.parametrize("path", PAGE_PATHS)
def test_images_have_alt_and_links_have_names(client, path):
    audit = PageAudit()
    audit.feed(client.get(path).get_data(as_text=True))

    for image in audit.images:
        assert image.get("alt", "").strip(), f"imagen sin alt en {path}: {image}"
    assert audit.links, f"página sin enlaces en {path}"
    for link in audit.links:
        attrs = link["attrs"]
        assert isinstance(attrs, dict)
        name = str(link["text"]).strip() or attrs.get("aria-label", "").strip()
        assert name, f"enlace sin nombre accesible en {path}: {attrs}"


@pytest.mark.parametrize("path", PAGE_PATHS)
def test_pages_have_no_forms_or_cart_controls(client, path):
    audit = PageAudit()
    audit.feed(client.get(path).get_data(as_text=True))

    for forbidden in ("form", "input", "select", "textarea", "button"):
        assert forbidden not in audit.tags, (path, forbidden)


def test_css_keeps_visible_focus_and_skip_link_styles():
    css = CSS_PATH.read_text(encoding="utf-8")
    assert ":focus-visible" in css
    assert "outline: var(--outline-width) solid var(--color-brand)" in css
    assert ".skip-link:focus-visible" in css
    assert "outline: none" not in css
    assert "min-height: var(--touch-target)" in css
    assert "@media (prefers-reduced-motion: no-preference)" in css
    assert "@supports (background: linear-gradient(in oklab, white, black))" in css


def _luminance(hex_color: str) -> float:
    value = hex_color.lstrip("#")
    channels = [int(value[index : index + 2], 16) / 255 for index in (0, 2, 4)]

    def linear(channel: float) -> float:
        return channel / 12.92 if channel <= 0.03928 else ((channel + 0.055) / 1.055) ** 2.4

    red, green, blue = (linear(channel) for channel in channels)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def _contrast(first: str, second: str) -> float:
    light, dark = sorted((_luminance(first), _luminance(second)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def test_palette_pairs_meet_wcag_aa_contrast():
    css = CSS_PATH.read_text(encoding="utf-8")
    tokens = dict(
        re.findall(r"(--color-[a-z-]+):\s*(#[0-9a-fA-F]{6});", css)
    )
    pairs = [
        ("ink", "paper", 7.0),
        ("ink", "surface", 7.0),
        ("ink", "accent-soft", 7.0),
        ("muted", "paper", 4.5),
        ("brand", "paper", 4.5),
        ("brand", "surface", 4.5),
        ("surface", "brand", 4.5),
        ("accent", "accent-soft", 4.5),
        ("accent", "surface", 4.5),
        ("accent", "paper", 4.5),
        ("muted", "accent-soft", 4.5),
        ("surface", "ink", 7.0),
        ("accent-bright", "ink", 7.0),
        ("ink", "accent-bright", 7.0),
        ("ink", "accent-bright-strong", 7.0),
        ("on-dark-muted", "ink", 4.5),
        ("danger", "paper", 4.5),
    ]
    for foreground, background, minimum in pairs:
        ratio = _contrast(tokens[f"--color-{foreground}"], tokens[f"--color-{background}"])
        assert ratio >= minimum, (foreground, background, round(ratio, 2), minimum)
