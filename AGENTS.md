# SemperLux — reglas para agentes

- Leer `specifications.md` antes de tocar código; allí están las especificaciones (S1–S13), el plan (T1–T9) y los criterios de aceptación.
- Proyecto de aprendizaje: tienda ficticia de productos de energía; no es un e-commerce real. Sin carrito, checkout, pagos, base de datos ni autenticación.
- Datos en `data/*.json` (generados por `scripts/build_data.py` desde `data/source/` y `data/editorial.json`); el código nunca lee el CSV en tiempo de ejecución.
- Frontend con CSS moderno nativo en `static/css/app.css`: capas `@layer` y tokens en `@layer tokens` antes de las reglas de componentes. Sin framework CSS, sin paso de compilación y sin Node en la app.
- Tono formal con trato de usted, frases completas y cuidadas; hablar del problema del cliente, sin lujo ni ficha técnica. Ver S6 en `specifications.md`.
- Skills del proyecto:
  - `modern-web-guidance`, instalada en `.agents/skills/modern-web-guidance/`: cargar con la herramienta `skill` antes de decidir patrones de HTML/CSS o en cualquier tarea de interfaz; seguir su flujo `search` → `retrieve` y aplicar sus guías.
  - `semperlux-ui`, propia del proyecto en `.opencode/skills/semperlux-ui/SKILL.md`: cargar con la herramienta `skill` o `@semperlux-ui` para cualquier cambio de interfaz o copy.
- Comandos desde la raíz, con el entorno virtual activado: `python scripts\build_data.py`, `flask --app app run --debug`, `python -m pytest`.

This project's Baseline target is Baseline Widely available.
