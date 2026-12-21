# SemperLux

Tienda ficticia de productos de energía (mini UPS, estaciones portátiles y bombillos) creada como proyecto de aprendizaje para practicar APIs, MCP, CSS moderno y skills con agentes de IA. No es un e-commerce real.

## Estado

En construcción. T1–T5 completadas (skills, datos, esqueleto Flask, inicio por necesidad y página de categoría); la ficha de producto está en curso. La planificación vive en [`specifications.md`](./specifications.md) y las reglas para agentes en [`AGENTS.md`](./AGENTS.md).

## Stack previsto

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

Pruebas: `python -m pytest`. La documentación completa (API, skills y verificación) se termina en T9.

## Skills

La skill `modern-web-guidance` no se versiona; se restaura desde el lockfile con `npx skills install`.
