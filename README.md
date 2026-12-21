# SemperLux

Tienda ficticia de productos de energía (mini UPS, estaciones portátiles y bombillos) creada como proyecto de aprendizaje para practicar APIs, MCP, CSS moderno y skills con agentes de IA. No es un e-commerce real.

## Estado

En construcción. T1–T7 completadas: skills, datos, esqueleto Flask, las tres pantallas (inicio por necesidad, categoría y ficha de producto) y la API JSON de lectura. Quedan pendientes la verificación final (T8) y la skill propia con el README completo (T9). La planificación vive en [`specifications.md`](./specifications.md) y las reglas para agentes en [`AGENTS.md`](./AGENTS.md).

## Stack

- Python + Flask, datos en JSON (sin base de datos).
- Plantillas Jinja y CSS moderno nativo, sin framework ni paso de compilación.
- Skills: Modern Web Guidance (`modern-web-guidance`) y una skill propia del proyecto.

## Puesta en marcha

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts\build_data.py
flask --app app run --debug
```

Pruebas: `python -m pytest`.

## API (solo lectura)

| Método y ruta | Respuesta |
| --- | --- |
| `GET /api/categories` | Cuatro categorías en orden de inicio, con su líder resumido y `product_count` |
| `GET /api/categories/<slug>` | Categoría con su líder y sus productos (líder primero) |
| `GET /api/products` | Los 15 productos |
| `GET /api/products/<sku>` | Un producto por su SKU comercial (incluido `BOM-SMT-001-KIT`) |

Todas responden `Content-Type: application/json; charset=utf-8` (UTF-8 sin escapar). Los recursos inexistentes devuelven `404` con `{"error": "not_found"}`.

```powershell
curl.exe http://127.0.0.1:5000/api/categories
curl.exe http://127.0.0.1:5000/api/categories/bombillo-smart-rgb
curl.exe http://127.0.0.1:5000/api/products
curl.exe http://127.0.0.1:5000/api/products/MINI-001
```

## Skills

La skill `modern-web-guidance` no se versiona; se restaura desde el lockfile con `npx skills install`.
