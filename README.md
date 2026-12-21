# SemperLux

Tienda ficticia de productos de energía (mini UPS, estaciones portátiles y bombillos) creada como proyecto de aprendizaje para practicar APIs, MCP, CSS moderno y skills con agentes de IA. No es un e-commerce real.

## Estado

Primera entrega completa (T1–T9): inicio por necesidad con los productos agrupados por categoría debajo, página de categoría con líder destacado, ficha de producto, bloque visible de manuales, API JSON de lectura y verificación final. Incluye la dirección visual «Foco de luz»: cabecera y pie en tinta, bloque líder con foco cálido, CTA en ámbar brillante, tarjetas limpias con realce al pasar el cursor y fondos ilustrados con velo en las cuatro tarjetas de necesidad (`static/imgs/semper_card_01..04.jpg`). La especificación y el plan viven en [`specifications.md`](./specifications.md); las reglas para agentes, en [`AGENTS.md`](./AGENTS.md).

## Stack

- Python 3.10+ (probado con 3.14) y Flask 3.1.3; datos en JSON, sin base de datos.
- Plantillas Jinja y CSS moderno nativo con capas `@layer` y tokens en `:root`; sin framework ni paso de compilación.
- Pruebas con pytest.
- Skills: Modern Web Guidance (`modern-web-guidance`) y la skill propia `semperlux-ui`.

## Puesta en marcha

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts\build_data.py
flask --app app run --debug
```

Abrir http://127.0.0.1:5000/. El bloque de manuales aparece en todas las páginas y las rutas desconocidas muestran una 404 en español.

Pruebas: `python -m pytest`.

## Datos

- `data/source/catalogo-distribuidor-completo-77851744.csv`: copia literal del catálogo original (15 productos).
- `data/categories.json`: categorías, textos de necesidad, orden del inicio y líderes.
- `data/content.json`: textos de tienda (bloque de manuales).
- `data/editorial.json`: overrides manuales; contiene el kit temporal de Aqara (`BOM-SMT-001-KIT`, `data_status: "temporary"`).
- `data/products.json`: generado por `python scripts\build_data.py`; no se edita a mano.

El script valida las invariantes (15 productos, conteos 4/5/3/3, SKU y `source_sku` únicos, cuatro líderes en su categoría, precios válidos) y es determinista.

## API (solo lectura)

| Método y ruta | Respuesta |
| --- | --- |
| `GET /api/categories` | Cuatro categorías en orden de inicio, con su líder resumido y `product_count` |
| `GET /api/categories/<slug>` | Categoría con su líder y sus productos (líder primero) |
| `GET /api/products` | Los 15 productos |
| `GET /api/products/<sku>` | Un producto por su SKU comercial (incluido `BOM-SMT-001-KIT`) |

Todas responden `Content-Type: application/json; charset=utf-8` (UTF-8 sin escapar). Los recursos inexistentes devuelven `404` con `{"error": "not_found"}`; solo se acepta `GET`.

```powershell
curl.exe http://127.0.0.1:5000/api/categories
curl.exe http://127.0.0.1:5000/api/categories/bombillo-smart-rgb
curl.exe http://127.0.0.1:5000/api/products
curl.exe http://127.0.0.1:5000/api/products/MINI-001
```

## Skills

- `modern-web-guidance` (Google Chrome): se instala en `.agents/skills/` y no se versiona; se restaura desde `skills-lock.json` con `npx skills install` (requiere Node.js 22+ solo para esta herramienta; la app no usa Node). Su configuración vive en `.mwgrc` (Baseline `widely`, telemetría desactivada).
- `semperlux-ui`: skill propia del proyecto en `.opencode/skills/semperlux-ui/SKILL.md`; se carga con `@semperlux-ui` o con la herramienta `skill` y resume tokens, tono, datos y comandos.
- `AGENTS.md` fija las reglas para agentes y el Baseline target (`Baseline Widely available`).

## Estructura

```text
app.py         Flask y páginas        api.py       API JSON
catalog.py     acceso a data/*.json  templates/   Jinja
data/          CSV fuente y JSON     static/      css/ (capas + tokens) e imgs/ (fondos)
scripts/       build_data.py         tests/       pytest
```

## Verificación

- `python -m pytest`: 128 pruebas en verde (datos, catálogo, rutas, API, accesibilidad, contraste AA y fondos de las tarjetas).
- Barrido real con Chrome headless a 320, 360, 768 y 1280 px: 84 combinaciones página/ancho sin desbordamiento horizontal.
- `npx modern-web-guidance@latest legacy-scan .`: 0 hallazgos en HTML/CSS.
- Teclado: el primer Tab muestra «Saltar al contenido» con foco visible.
