# SemperLux — Especificaciones y plan de la primera entrega

> Documento de trabajo · 21 de diciembre de 2026
> Fuentes: `plan/plan.txt`, `plan/catalogo-distribuidor-completo-77851744.csv` y documentación oficial citada en §13.
> Estado: propuesta para revisión. Todavía no se ha escrito código de la aplicación.

**En una frase:** SemperLux es una tienda ficticia de productos de energía para practicar APIs, MCP, CSS moderno y skills con agentes. La primera entrega son tres pantallas (inicio por necesidad, categoría con líder destacado y ficha de producto), un bloque visible de manuales, una API JSON de lectura y la incorporación de skills con Modern Web Guidance.

## Ruta rápida

1. Revisar las decisiones y supuestos vigentes (§9); D1 (kit de Aqara) y D7 (CSS nativo en lugar de Tailwind) ya están decididos.
2. Ejecutar T1 (skills y `AGENTS.md`) y T2 (datos).
3. Construir en orden: esqueleto y tokens (T3) → inicio (T4) → categoría (T5) → ficha (T6) → API (T7) → verificación (T8) → skill propia y README (T9).

---

## 1. Resumen, alcance y no objetivos

### 1.1 Estado actual de la carpeta

- Repositorio git local con remoto público `https://github.com/dcast3ll/semperlux` (rama `main`). Primera entrega completada: T1 a T9 (skills, `AGENTS.md`, pipeline de datos, esqueleto Flask con tokens, las tres pantallas, la API JSON de lectura, la verificación final y la skill propia con el README completo). Además se aplicó la dirección visual «Foco de luz», inspirada en la plantilla electme y adaptada al tono: cabecera y pie en tinta, CTA y precio del líder en ámbar brillante, bloque líder con foco cálido y tarjetas limpias con realce. El inicio muestra también los productos agrupados por categoría (cambio aprobado sobre S1).
- `plan/plan.txt` (20 líneas): boceto con decisiones tomadas, primera entrega y tono.
- `plan/catalogo-distribuidor-completo-77851744.csv`: 15 productos, 7 columnas, sin celdas vacías; 4 / 5 / 3 / 3 productos por categoría. El boceto lo llama `catalogo-distribuidor.csv`; el archivo real tiene el sufijo `-completo-77851744`.
- `AGENTS.md`, `.mwgrc` y `skills-lock.json` configuran las reglas para agentes, Modern Web Guidance (Baseline `widely`, sin telemetría) y el lockfile de skills. La skill instalada vive en `.agents/skills/modern-web-guidance/` (fuera de git; se restaura con `npx skills install`).
- Entorno local verificado: Python 3.14.10, Node v26.13.0, npm 11.20.0, git 2.56.0. Las skills globales de OpenCode están en `~/.config/opencode/skills`.

### 1.2 Dentro de la primera entrega

- Pantalla principal con cuatro entradas por necesidad y, debajo, los productos agrupados por categoría (S1).
- Página de categoría: líder grande arriba con precio en dólares visible; resto de la categoría más discreto debajo.
- Ficha de producto: foto, marca, modelo, precio y texto de `features`. Sin carrito ni checkout.
- Bloque visible sobre los manuales (escrito y video) en todas las páginas.
- Estructura de carpetas clara, con los datos separados del código y listos para un MCP futuro.
- API JSON de lectura de la misma información (propuesta P1).
- Tokens de diseño definidos en CSS antes de escribir reglas de componentes, con CSS moderno nativo (sin Tailwind ni paso de compilación; decisión D7).
- Skills: instalar Modern Web Guidance, configurar `AGENTS.md` con Baseline y crear la skill propia `semperlux-ui` (propuesta P4).
- `README.md` con los comandos para ejecutar el proyecto.

### 1.3 Fuera de alcance

- Carrito, checkout, pagos, pedidos, inventario, cuentas, autenticación, base de datos y panel de administración.
- Buscador, filtros, comparador o reseñas (no fueron pedidos).
- Servidor MCP funcionando (solo se prepara la base: datos separados + API).
- URLs o descargas de manuales: el CSV no trae esos datos; el bloque es informativo.
- Tailwind CSS, frameworks de UI y cualquier paso de compilación de CSS (decisión D7).
- Modo oscuro, varios idiomas, analítica, PWA y JavaScript propio.
- Copias locales de las imágenes: se usan las `imagen_url` externas del CSV.

---

## 2. Decisiones tomadas y propuestas

### 2.1 Decisiones ya tomadas (del boceto)

| Área | Decisión |
| --- | --- |
| Propósito | Proyecto de aprendizaje para practicar APIs, MCP y frontend (el boceto pedía Tailwind; revisado a CSS moderno nativo en D7). Tienda ficticia, no un e-commerce real. |
| Backend | Python con Flask; datos en archivos JSON; sin base de datos por ahora. |
| Frontend | Definir tokens (paleta, escala de tipos y espacios) antes de escribir clases. El boceto pedía Tailwind con CLI standalone, sin Node; revisado a CSS moderno nativo en D7. |
| Datos | CSV de 7 columnas: `categoria`, `sku`, `marca`, `modelo`, `precio_usd`, `imagen_url`, `features`. Cuatro categorías. El texto de `features` ya trae lo importante. |
| Líderes | OLAX D8 PRO de $40; EcoFlow RIVER 2 Max de $540; Aimantex 12W de $6; Aqara T2 de $22, que se vende como kit con hub. |
| Entrega 1 | Inicio por necesidad (cuatro entradas) con los productos agrupados por categoría debajo (revisión posterior, ver S1), categoría con líder destacado, ficha de producto, bloque de manuales y carpetas con datos separados. |
| Tono | «gente sencilla, no lujo. Se habla del problema, no de la ficha técnica. Nada de casas espectaculares.» Trato formal con toque mínimo de cercanía: usted, frases completas y cuidadas, sin coloquialismos ni chistes; la cercanía se nota al hablar del problema real, no en confianzas ni diminutivos. |
| Extra fuera del boceto | Aprender la funcionalidad de skills incorporando Modern Web Guidance. |

### 2.2 Propuestas y por qué

El boceto pide decir si hay una forma mejor y explicar por qué; la decisión final es suya.

| # | Propuesta | Por qué | Si se acepta |
| --- | --- | --- | --- |
| P1 | Incluir una API JSON de lectura en esta primera entrega (`/api/...`) | Se practica APIs desde ya y el MCP futuro consume el mismo contrato sin rehacer nada; el coste es bajo porque `catalog.py` ya expone los datos. | S8, T7 |
| P2 | Guardar necesidades, slugs, líderes y textos de tienda en `data/categories.json` y `data/content.json` | Cumple mejor «datos separados del código»: el copy y las entradas por necesidad se editan sin tocar HTML, y un MCP puede servirlos después. | S7, T2 |
| P3 | Conservar `features` literal y agregar `features_display` con corrección revisada solo de tildes y mayúsculas | Las filas MINI-* y EST-* del CSV vienen sin tildes («Bateria», «segun», «Version», «inalambrica»); las BOM-* ya las traen. Una tienda seria y cuidada merece ortografía correcta sin alterar cifras ni advertencias. | S7, T2 |
| P4 | Crear una skill propia `semperlux-ui` además de instalar Modern Web Guidance | Es la mejor forma de aprender skills: MWG es una skill de terceros ya hecha; la propia captura tokens, tono, data y comandos para cualquier sesión futura. | S12, T9 |
| P5 | Bloque de manuales como banda visible en `base.html` (todas las páginas) | Interpreta «bloque visible» de forma consistente con un solo parcial; no colapsado ni modal; sin enlaces porque no hay URLs en los datos. | S4 |
| P6 | Declarar `Baseline Widely available` en `AGENTS.md` | Es el valor que MWG asume si no se configura; declararlo lo hace explícito y adecuado para público con equipos modestos. | S11, T1 |
| P7 | Primera entrega sin JavaScript propio (HTML + CSS nativo) | Todo lo pedido son enlaces y páginas; menos superficie, más foco en CSS, APIs y skills, y alineado con el enfoque de plataforma web de MWG. | S10 |

### 2.3 Decisiones revisadas tras el boceto

| # | Decisión | Por qué | Impacto |
| --- | --- | --- | --- |
| D1 | El líder de Bombillo smart RGB es el kit de Aqara T2 con SKU temporal `BOM-SMT-001-KIT` (origen `BOM-SMT-001`), precio $21,99 y nota «Se vende como kit con hub.». El override vive en `data/editorial.json`, marcado con `data_status: "temporary"`, hasta tener el dato real del distribuidor. No se nombra modelo de hub porque el dato no lo trae. | No se encontró un SKU real del kit en la web (los buscadores bloquearon las consultas el 2026-12-21); el boceto afirma que el líder se vende como kit con hub y la CSV trae el precio del bombillo. | §3, S2, S3, T2 |
| D7 | Se reemplaza Tailwind CSS por CSS moderno nativo: tokens como custom properties, capas `@layer`, grid, `clamp()` y buenas prácticas que promueve Modern Web Guidance. Sin framework, sin paso de compilación y sin Node para la app. Contrapartida: no se practica Tailwind en esta entrega. | El sitio son tres plantillas; el objetivo de aprender skills con MWG se aprovecha más escribiendo CSS de plataforma directamente; se elimina el binario y el proceso de build; los tokens quedan listos para trasladarlos a Tailwind v4 (`@theme`) si se retoma como práctica más adelante. | §5, S9, S10, T3, §6 |

---

## 3. Datos y modelo

### 3.1 Hallazgos del CSV

- **Conteo:** 15 productos — Mini UPS DC 4, Estación portátil 5, Bombillo recargable 3, Bombillo smart RGB 3. SKU únicos (`MINI-001..004`, `EST-001..005`, `BOM-REC-001..003`, `BOM-SMT-001..003`). Ninguna celda vacía.
- **Líderes en los datos:**

| Categoría visible | slug | Necesidad (copy vigente) | Líder (sku y nombre) | Precio CSV |
| --- | --- | --- | --- | --- |
| Mini UPS DC | `mini-ups-dc` | Siga conectado en todo momento | `MINI-001` · OLAX D8 PRO | 40.00 |
| Estación portátil | `estacion-portatil` | Mantenga sus equipos con energía | `EST-001` · EcoFlow RIVER 2 Max | 539.99 |
| Bombillo recargable | `bombillo-recargable` | Ilumine su hogar cuando lo necesite | `BOM-REC-001` · Aimantex Bombillo recargable 12W | 6.00 |
| Bombillo smart RGB | `bombillo-smart-rgb` | Disfrute de luz inteligente en su hogar | `BOM-SMT-001-KIT` (origen `BOM-SMT-001`) · Aqara LED Bulb T2 RGB CCT E27 (LB-L02D) | 21.99 |

- **Precios:** el boceto redondea $539.99 → $540 y $21.99 → $22. El dato manda: se muestra el valor exacto de la CSV (supuesto D2).
- **Ortografía:** las filas MINI-* y EST-* no traen tildes («Bateria», «segun», «mas economico», «Version», «inalambrica»); las BOM-* ya las traen. Los nombres visibles usan ortografía correcta («Estación portátil», etc.) y `features_display` corrige solo esas tildes (P3, D3).
- **Advertencias que no se deben quitar ni suavizar:** el texto trae salvedades como «Bateria: no publicada por el fabricante», «Descatalogado por el fabricante; precio de minorista» (EST-004), «Sin batería: no es de emergencia.» (Bombillo smart RGB) y «Rango en Venezuela: US$700 a US$1.044» (EST-005). Son parte del dato.
- **Kit Aqara (D1):** el boceto dice «se vende como kit con hub», pero la CSV solo trae el bombillo ($21.99) y dice que requiere hub; no hay SKU, precio ni modelo de hub. El líder usa el SKU temporal `BOM-SMT-001-KIT` (origen `BOM-SMT-001`), mantiene el precio de la CSV ($21,99) y muestra la nota «Se vende como kit con hub.»; queda marcado como temporal en `data/editorial.json`.
- **Manuales:** no hay URL ni campo de manual en la CSV; el bloque de manuales es informativo.
- **Imágenes:** las 15 `imagen_url` respondieron el 2026-12-21 con `curl` (HTTP 200/206). Las 4 de `ecdn6-nc.globalso.com` fallan la verificación SSL con `urllib` de Python, pero cargan con `curl`/certificados de Windows (ver §11).

### 3.2 Cadena de datos

```text
plan/catalogo-distribuidor-completo-77851744.csv   (original; no se modifica)
        │ copia
        ▼
data/source/catalogo-distribuidor-completo-77851744.csv
        │ scripts/build_data.py   (lee el CSV, data/categories.json y data/editorial.json; salida determinista)
        ▼
data/products.json
        +
data/categories.json (manual)  +  data/content.json (manual)  +  data/editorial.json (overrides manuales)
        │
        ▼
catalog.py   →   plantillas Jinja (páginas)   y   api.py (/api)
```

- `scripts/build_data.py` valida invariantes y termina con código distinto de cero si alguna falla: 15 productos (una salida por cada fila del CSV); 4 categorías con conteos 4/5/3/3; `sku`, `source_sku` y slug únicos; cada `leader_sku` existe y pertenece a su categoría; exactamente 4 líderes; `price_usd` numérico y mayor que 0; `image_url` y `features` no vacíos.
- Los overrides de `data/editorial.json` se aplican por `source_sku`; pueden cambiar el `sku` comercial y agregar campos como `note` o `data_status`.
- Cada categoría de `data/categories.json` mapea su `source_category` (texto crudo de la columna `categoria` del CSV) a `slug` y `name`; el build usa ese mapeo para `category_slug` y `category_name`.
- `catalog.py` es la única pieza de código que lee `data/`; plantillas y API nunca abren archivos.

### 3.3 Esquemas JSON

`data/products.json` (generado):

```json
{
  "schema_version": 1,
  "source": "catalogo-distribuidor-completo-77851744.csv",
  "products": [
    {
      "sku": "MINI-001",
      "source_sku": "MINI-001",
      "category_slug": "mini-ups-dc",
      "category_name": "Mini UPS DC",
      "brand": "OLAX",
      "model": "D8 PRO",
      "price_usd": 40,
      "image_url": "https://ecdn6-nc.globalso.com/upload/p/4099/image_other/2026-08/d8-pro-07-2.jpg",
      "features": "Respaldo DC para router y CCTV. ...",
      "features_display": "Respaldo DC para router y CCTV. ...",
      "is_leader": true
    }
  ]
}
```

Entrada resultante para el kit de Aqara (override de `data/editorial.json`):

```json
{
  "sku": "BOM-SMT-001-KIT",
  "source_sku": "BOM-SMT-001",
  "category_slug": "bombillo-smart-rgb",
  "category_name": "Bombillo smart RGB",
  "brand": "Aqara",
  "model": "LED Bulb T2 RGB CCT E27 (LB-L02D)",
  "price_usd": 21.99,
  "image_url": "https://eu.aqara.com/cdn/shop/files/Aqara-Smart-Bulb-T2---E26_E27-rgb.webp",
  "features": "Protocolo: Zigbee 3.0 y Thread (Matter). ...",
  "features_display": "Protocolo: Zigbee 3.0 y Thread (Matter). ...",
  "is_leader": true,
  "note": "Se vende como kit con hub.",
  "data_status": "temporary"
}
```

`data/editorial.json` (manual; solo lo necesario para los datos que el CSV no trae):

```json
{
  "schema_version": 1,
  "overrides": {
    "BOM-SMT-001": {
      "sku": "BOM-SMT-001-KIT",
      "note": "Se vende como kit con hub.",
      "data_status": "temporary"
    }
  }
}
```

`data/categories.json` (manual; el orden del arreglo es el orden en el inicio: mini, estación, recargable, smart RGB):

```json
{
  "schema_version": 1,
  "categories": [
    {
      "slug": "mini-ups-dc",
      "name": "Mini UPS DC",
      "source_category": "Mini UPS DC",
      "need_title": "Siga conectado en todo momento",
      "leader_sku": "MINI-001"
    },
    {
      "slug": "bombillo-smart-rgb",
      "name": "Bombillo smart RGB",
      "source_category": "Bombillo smart RGB",
      "need_title": "Disfrute de luz inteligente en su hogar",
      "leader_sku": "BOM-SMT-001-KIT"
    }
  ]
}
```

La nota del kit vive en el producto (`note`), no en la categoría; así se muestra igual en el bloque del líder y en su ficha.

`data/content.json` (manual):

```json
{
  "schema_version": 1,
  "manuals": {
    "title": "Manuales incluidos",
    "body": "Todos los productos vienen con manual escrito y en video, explicados para que cualquiera los instale sin ayuda."
  }
}
```

La frase de `body` proviene del boceto («todos los productos vienen con manual escrito y en video, explicados para que cualquiera los instale sin ayuda.»); en pantalla se muestra en sentence case. El título es copy editable.

---

## 4. Especificaciones funcionales (S1–S13)

### S1 — Inicio por necesidad y productos por categoría

- Ruta `/`.
- Muestra exactamente cuatro entradas, una por necesidad, en este orden: «Siga conectado en todo momento» (Mini UPS DC), «Mantenga sus equipos con energía» (Estación portátil), «Ilumine su hogar cuando lo necesite» (Bombillo recargable) y «Disfrute de luz inteligente en su hogar» (Bombillo smart RGB). Es el copy positivo y formal aprobado por el responsable; sustituye a las frases del boceto.
- Cada entrada enlaza a su categoría: `/categoria/mini-ups-dc`, `/categoria/estacion-portatil`, `/categoria/bombillo-recargable`, `/categoria/bombillo-smart-rgb`.
- Cada tarjeta de necesidad lleva una ilustración de fondo decorativa propia con un velo cálido para el contraste del texto (en móvil el velo es más cubriente).
- Debajo de las cuatro entradas muestra los productos agrupados por categoría, en el mismo orden: un bloque por categoría con su nombre como título enlazado a la página de categoría y sus productos en tarjetas compactas, con el líder primero y marcado con la insignia «Destacado». Cada tarjeta enlaza a la ficha del producto. Es un cambio aprobado por el responsable: el boceto original no listaba productos en el inicio.
- **Aceptación:** 4 enlaces de necesidad en orden y 4 bloques de categoría en orden con sus 15 productos (4/5/3/3), líder primero y marcado, imágenes con `loading="lazy"`; todos los enlaces abren su página; navegables con teclado; sin scroll horizontal desde 360 px.

### S2 — Página de categoría

- Ruta `/categoria/<slug>`; slug desconocido → 404 (S5).
- Zona superior: el producto líder grande (imagen, marca, modelo, precio en USD bien visible, `note` del producto si existe —por ejemplo «Se vende como kit con hub.»— y enlace a su ficha).
- Debajo: el resto de productos de la categoría en formato más discreto (imagen, marca, modelo, precio y enlace a su ficha).
- El líder no se repite en la lista inferior.
- **Aceptación:** conteos correctos (Mini UPS 1 líder + 3; Estación 1 + 4; Bombillo recargable 1 + 2; Bombillo smart RGB 1 + 2); el precio del líder se ve sin hacer clic; la nota del kit se ve en smart RGB; todos los enlaces abren su ficha.

### S3 — Ficha de producto

- Ruta `/producto/<sku>`; SKU desconocido → 404 (S5).
- Muestra: imagen, marca, modelo, precio en USD, texto completo de `features_display`, `note` si existe y enlace de regreso a su categoría.
- Sin carrito, sin checkout, sin botón de compra ni formularios.
- **Aceptación:** los 15 SKUs (incluido `BOM-SMT-001-KIT`) responden 200; ningún campo visible vacío; el texto de features aparece completo, incluidas sus advertencias; imagen con texto alternativo.

### S4 — Bloque visible de manuales

- Banda visible con el mensaje: «Todos los productos vienen con manual escrito y en video, explicados para que cualquiera los instale sin ayuda.»
- Presente en todas las páginas mediante un parcial incluido en `base.html`, encima del pie; visible sin interacción (no colapsado, no modal); sin enlaces mientras no haya URLs en los datos (supuesto D4).
- **Aceptación:** el texto aparece en el HTML de `/`, de cada categoría y de cada ficha.

### S5 — Navegación, títulos y errores

- `<html lang="es">`; `<title>` por página con el nombre de la sección y «SemperLux».
- Encabezado con la marca «SemperLux» enlazando a `/`.
- Página 404 en español y con enlace a inicio para rutas, categorías o SKU desconocidos.
- La navegación funciona sin JavaScript.

### S6 — Tono y copy

- Reglas del boceto, literales: «gente sencilla, no lujo. Se habla del problema, no de la ficha técnica. Nada de casas espectaculares.» «Formal, con un toque mínimo de cercanía. Trato de usted, frases completas y cuidadas, sin coloquialismos ni chistes. La cercanía se nota en que le hablamos del problema real del cliente, no en confianzas ni en diminutivos.»
- Español correcto con tildes y signos de puntuación.
- No inventar datos, precios, promesas, stock, manuales ni URLs. No convertir advertencias del dato en afirmaciones de marketing.
- Los textos de las cuatro necesidades son los de S1 (copy positivo y formal aprobado por el responsable; sustituye a las frases del boceto) y se muestran tal cual. El mensaje de manuales proviene del boceto y se conserva en sentence case.
- **Aceptación:** revisión de copy contra esta lista; sin voseo, coloquialismos ni diminutivos; las cadenas exactas presentes.

### S7 — Datos reproducibles y separados

- Los datos viven en `data/*.json`; ningún template ni módulo web lee CSV.
- `scripts/build_data.py` regenera `products.json` desde `data/source/`, `data/categories.json` y `data/editorial.json` de forma determinista (sin marcas de tiempo) y valida las invariantes de §3.2.
- `features` conserva el texto original; `features_display` solo corrige ortografía (tildes y mayúsculas) con revisión; cifras, advertencias y significado quedan intactos (propuesta P3).
- **Aceptación:** ejecutar el script genera el JSON y reporta invariantes en verde; repetir la ejecución produce el mismo archivo; el kit de Aqara queda con `sku` `BOM-SMT-001-KIT`, `source_sku` `BOM-SMT-001`, `note` y `data_status: "temporary"`.

### S8 — API JSON de lectura (propuesta P1)

| Método y ruta | Respuesta |
| --- | --- |
| `GET /api/categories` | `{"categories":[{slug, name, need_title, leader_sku, leader:{sku, brand, model, price_usd}, product_count}]}` en el orden del inicio |
| `GET /api/categories/<slug>` | Categoría con `leader_sku`, `leader` y `products` (líder primero); 404 JSON si no existe |
| `GET /api/products` | `{"products":[...]}` con los 15 productos |
| `GET /api/products/<sku>` | Objeto producto de `products.json`; 404 JSON si no existe |

- `Content-Type: application/json; charset=utf-8`; solo GET; sin autenticación; error uniforme `{"error": "not_found"}`.
- **Aceptación:** los cuatro endpoints responden; los valores coinciden con las páginas (incluido `note` y `data_status` del kit); slug/SKU inexistente devuelve 404 JSON.

### S9 — Tokens antes de estilos y CSS moderno nativo

- `static/css/app.css` declara el orden de capas `@layer reset, tokens, base, layout, components, utilities;` y define los tokens de §5 en `@layer tokens { :root { ... } }` antes de cualquier regla base o de componente.
- Las reglas de base, layout y componentes consumen los tokens con `var(--...)`; no se repiten colores ni medidas literales fuera de `@layer tokens` sin justificación.
- Se usan clases de componente por parcial (`.need-card`, `.leader`, `.product-card`, `.manuals-band`, etc.) y recursos de CSS moderno recomendados por MWG (custom properties, capas, grid, `clamp()`, `:focus-visible`, `text-wrap`, container queries si aportan) con degradación segura.
- Sin framework CSS, sin paso de compilación y sin Node: el navegador recibe `app.css` tal como está.
- **Aceptación:** el sitio se ve correcto solo con `app.css`; editar `app.css` y recargar muestra el cambio; no existen `package.json`, `node_modules`, `tailwindcss.exe` ni CSS generado.

### S10 — Calidad de interfaz

- Mobile-first, sin scroll horizontal desde 360 px (objetivo 320 px); líder en dos columnas en pantallas grandes y apilado en móvil.
- Jerarquía clara: el líder domina; los productos secundarios quedan discretos.
- Contraste AA (los pares de §5 fueron verificados), foco visible, navegación completa con teclado, `alt` con `{marca} {modelo}` o equivalente, `loading="lazy"` en imágenes bajo el pliegue y dimensiones o `aspect-ratio` para evitar saltos de diseño, áreas táctiles de al menos 44 px, respeto a `prefers-reduced-motion`.
- Sin JavaScript propio en la primera entrega (propuesta P7).
- **Aceptación:** revisión manual en 360, 768 y 1280 px; recorrido con teclado de inicio a ficha; sin saltos visibles al cargar.

### S11 — Skills: Modern Web Guidance instalada y configurada

- Instalar la skill `modern-web-guidance` en el proyecto y dejar constancia de la ruta real resultante (por ejemplo `.opencode/skills/modern-web-guidance/`).
- Crear `AGENTS.md` con las reglas del proyecto y la línea `This project's Baseline target is Baseline Widely available.` (supuesto D6).
- Node ≥ 22 se usa solo como herramienta del agente para el CLI de MWG; la aplicación no depende de Node.
- En cada tarea de interfaz, el agente consulta la skill antes de decidir patrones de HTML/CSS.
- **Aceptación:** la skill aparece en la lista de skills disponibles de OpenCode, se carga con la herramienta `skill` y una consulta de prueba devuelve guías; `AGENTS.md` existe.

### S12 — Skill propia `semperlux-ui` (propuesta P4)

- `.opencode/skills/semperlux-ui/SKILL.md` con una descripción de una línea, palabras disparadoras y un cuerpo conciso (objetivo 180–450 tokens, siguiendo las reglas locales de `skill-creator`). Incluye: tokens en `app.css`, reglas de tono, fuente de datos, comandos, prohibición de carrito y uso de MWG para patrones web. Se registra en `AGENTS.md`.
- **Aceptación:** se puede cargar por `@semperlux-ui` o con la herramienta `skill`; sus comandos funcionan desde una sesión limpia.

### S13 — Documentación de uso

- `README.md` en español: requisitos (Python, Flask), instalación, comandos (datos, ejecutar la app, tests), API con ejemplos, skills (MWG y propia) y enlace a `specifications.md`.
- **Aceptación:** siguiendo el README desde cero se levanta la aplicación.

---

## 5. Diseño visual y tokens

**Principios (dirección «Foco de luz»):** tienda seria y cercana con un gesto visual más llamativo, inspirado en la plantilla electme y adaptado a nuestro tono. Base papel cálida; cabecera y pie en tinta azul grafito; bloque líder sobre tinta con la foto del producto en un foco de luz cálido; CTA principal y precio del líder en ámbar brillante (`--color-accent-bright`) con texto en tinta; el ámbar oscuro (`--color-accent`) se usa sobre fondos claros (precio de ficha, subrayado de sección, acentos). Tarjetas claras con degradado cálido sutil y realce al pasar el cursor. Nada de urgencia falsa, popups, dorados ni negros de lujo ni imágenes de casas: la foto del producto manda. El precio del líder es el elemento más visible de la categoría. Un solo tema claro.

**Paleta propuesta** (custom properties en `@layer tokens`; contrastes AA verificados el 2026-12-21; se ajustan si la comprobación visual lo pide):

| Token | Valor | Uso |
| --- | --- | --- |
| `--color-paper` | `#F7F5F0` | Fondo de página |
| `--color-surface` | `#FFFFFF` | Tarjetas, panel de manuales y superficies |
| `--color-ink` | `#1F2933` | Texto principal, títulos, cabecera, pie y bloque líder |
| `--color-muted` | `#52606D` | Texto secundario y metadatos |
| `--color-border` | `#D8D2C4` | Bordes y separadores |
| `--color-brand` | `#0E5A6B` | Enlaces, foco en superficies claras y hover de tarjetas |
| `--color-brand-strong` | `#0A4452` | Hover de enlaces y títulos de tarjeta |
| `--color-accent` | `#B45309` | Ámbar oscuro: precio en fondos claros, subrayado de sección, índice y detalles sobre claro |
| `--color-accent-soft` | `#FDF3DC` | Fondo cálido de manuales y paradas de degradado |
| `--color-accent-bright` | `#F6C453` | Ámbar brillante: CTA principal, precio del líder, «Destacado» y foco sobre tinta |
| `--color-accent-bright-strong` | `#EAB13A` | Hover y activo del CTA |
| `--color-on-dark-muted` | `#C7D0D9` | Texto secundario sobre tinta (pie) |
| `--color-danger` | `#B42318` | Errores |

**Luz, profundidad y movimiento** (custom properties en `@layer tokens`; la interpolación usa `in oklab` con `@supports` y degradado de reserva sin él):

| Token | Valor | Uso |
| --- | --- | --- |
| `--gradient-card` | `linear-gradient(140deg, surface → #FFF8E8 → accent-soft)` | Fondo de reserva de las tarjetas de necesidad |
| `--gradient-card-veil` | `linear-gradient(90deg, rgb(255 253 248 / 0.97) → … → 0)`: cubriente en móvil; se aclara desde 48rem | Velo sobre la ilustración para mantener el contraste del texto |
| `--gradient-spotlight` | `radial-gradient(circle at 50% 45%, #FFFDF7 → accent-soft → paper)` | Foco de luz en la imagen del líder y de la ficha |
| `--shadow-card` | Dos sombras suaves en capas | Tarjetas, líder, ficha y panel de características |
| `--shadow-card-hover` | Dos sombras elevadas en capas | Hover de tarjetas y líder |
| `--shadow-glow` | `0 0 14px rgb(246 196 83 / 0.75)` | Punto de marca e icono de manuales |
| `--motion-fast` | `150ms` | Duración de transiciones hover y press |
| `--motion-ease` | `ease-out` | Curva de transiciones |
| `--in-oklab` | `in oklab` vía `@supports`; vacío como reserva | Interpolación de degradados |

**Escala tipográfica** (una sola familia del sistema; sin fuentes externas):

| Token | Tamaño | Interlineado | Uso |
| --- | --- | --- | --- |
| `--text-xs` | 0.75rem (12 px) | `--leading-xs: 1.4` | Etiquetas y notas |
| `--text-sm` | 0.875rem (14 px) | `--leading-sm: 1.45` | Metadatos y texto secundario |
| `--text-base` | 1rem (16 px) | `--leading-base: 1.6` | Cuerpo de texto |
| `--text-lg` | 1.25rem (20 px) | `--leading-lg: 1.5` | Entradilla |
| `--text-xl` | 1.5rem (24 px) | `--leading-xl: 1.3` | Títulos de sección |
| `--text-2xl` | 2rem (32 px) | `--leading-2xl: 1.2` | Título de página |
| `--text-3xl` | 2.5rem (40 px) | `--leading-3xl: 1.15` | Título de necesidad en el inicio |

`--font-sans: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif`.

**Espaciado, contenedor y radios** (base de 4 px):

| Token | Valor | Uso |
| --- | --- | --- |
| `--space-1` | `0.25rem` (4 px) | Detalles mínimos |
| `--space-2` | `0.5rem` (8 px) | Separaciones cortas |
| `--space-3` | `0.75rem` (12 px) | Separaciones cortas |
| `--space-4` | `1rem` (16 px) | Espaciado base |
| `--space-6` | `1.5rem` (24 px) | Bloques internos |
| `--space-8` | `2rem` (32 px) | Separación de bloques |
| `--space-12` | `3rem` (48 px) | Separación de secciones en móvil |
| `--space-16` | `4rem` (64 px) | Separación de secciones en escritorio |
| `--space-24` | `6rem` (96 px) | Aire en bloques destacados |
| `--content-max` | `72rem` (1152 px) | Ancho máximo del contenedor |
| `--gutter` | `clamp(1rem, 4vw, 2rem)` | Márgenes laterales de página |
| `--section-gap` | `clamp(3rem, 8vw, 6rem)` | Separación vertical entre secciones |
| `--radius-sm` | `0.25rem` | Detalles pequeños |
| `--radius-md` | `0.5rem` | Tarjetas y bloques |
| `--radius-lg` | `0.75rem` | Bloque destacado del líder |
| `--outline-width` | `3px` | Grosor del anillo de foco |
| `--outline-offset` | `2px` | Separación del anillo de foco |
| `--touch-target` | `2.75rem` (44 px) | Altura mínima de controles táctiles |

Ritmo sugerido: márgenes laterales con `--gutter`; separación entre secciones con `--section-gap`; inicio en una columna en móvil y dos en pantallas medianas; productos secundarios en 1–2–3 columnas.

**Esqueleto de `static/css/app.css`** (los tokens deben existir y ser la única fuente de colores y medidas antes de escribir reglas de componentes):

```css
@layer reset, tokens, base, layout, components, utilities;

@layer tokens {
  :root {
    --color-paper: #f7f5f0;
    --color-surface: #ffffff;
    --color-ink: #1f2933;
    --color-muted: #52606d;
    --color-border: #d8d2c4;
    --color-brand: #0e5a6b;
    --color-brand-strong: #0a4452;
    --color-accent: #b45309;
    --color-accent-soft: #fdf3dc;
    --color-danger: #b42318;

    --font-sans: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

    --text-xs: 0.75rem;
    --leading-xs: 1.4;
    --text-sm: 0.875rem;
    --leading-sm: 1.45;
    --text-base: 1rem;
    --leading-base: 1.6;
    --text-lg: 1.25rem;
    --leading-lg: 1.5;
    --text-xl: 1.5rem;
    --leading-xl: 1.3;
    --text-2xl: 2rem;
    --leading-2xl: 1.2;
    --text-3xl: 2.5rem;
    --leading-3xl: 1.15;

    --space-1: 0.25rem;
    --space-2: 0.5rem;
    --space-3: 0.75rem;
    --space-4: 1rem;
    --space-6: 1.5rem;
    --space-8: 2rem;
    --space-12: 3rem;
    --space-16: 4rem;
    --space-24: 6rem;

    --content-max: 72rem;
    --gutter: clamp(1rem, 4vw, 2rem);
    --section-gap: clamp(3rem, 8vw, 6rem);

    --radius-sm: 0.25rem;
    --radius-md: 0.5rem;
    --radius-lg: 0.75rem;
    --outline-width: 3px;
    --outline-offset: 2px;
    --touch-target: 2.75rem;
  }
}
```

La implementación vigente añade a `@layer tokens` los tokens de luz, profundidad y movimiento (`--gradient-*`, `--shadow-*`, `--motion-*`, `--in-oklab` con `@supports`) y aplica la dirección «Foco de luz»: cabecera y pie en tinta, bloque líder y foco de la ficha con degradado cálido, CTA en ámbar brillante, subrayado de sección, índice decorativo en las tarjetas de necesidad, icono en el bloque de manuales y transiciones de 150 ms solo con `prefers-reduced-motion: no-preference`. Cada tarjeta de necesidad usa una ilustración de fondo propia (`static/imgs/semper_card_01..04.jpg`, 900×420) asignada por `data-category`, con `--gradient-card-veil` encima para garantizar el contraste del texto; las tarjetas se disponen en una columna hasta 64rem y en dos columnas desde 64rem.

Antes de definir tokens o arquitectura CSS, consultar en MWG las guías `css`, `design-token-reactivity`, `responsive-design`, `accessibility`, `natural-interactions` y `visual-effects`.

---

## 6. Arquitectura y estructura de carpetas

```text
semperlux/
├── AGENTS.md                    # reglas del proyecto y Baseline target (MWG)
├── README.md                    # instalación, comandos, API y skills
├── specifications.md            # este documento
├── requirements.txt             # Flask (y pytest si se incluyen tests)
├── .mwgrc                       # config de MWG: baseline "widely" y telemetría desactivada
├── skills-lock.json             # lockfile de skills (origen, commit y hash de MWG)
├── .gitignore                   # ignora .atl/ (estado local del registro de skills)
├── .agents/
│   └── skills/
│       └── modern-web-guidance/ # skill instalada con el CLI de MWG (ruta de compatibilidad que descubre OpenCode)
├── .opencode/
│   └── skills/
│       └── semperlux-ui/        # skill propia del proyecto
├── .atl/
│   └── skill-registry.md        # índice de skills del proyecto (skill-registry)
├── app.py                       # aplicación Flask y rutas de páginas
├── api.py                       # blueprint /api (JSON, solo lectura)
├── catalog.py                   # única puerta de entrada a data/*.json
├── data/
│   ├── source/
│   │   └── catalogo-distribuidor-completo-77851744.csv
│   ├── products.json            # generado por scripts/build_data.py
│   ├── categories.json          # necesidades, slugs y líderes (manual)
│   ├── content.json             # textos de tienda: bloque de manuales (manual)
│   └── editorial.json           # overrides manuales; incluye el kit temporal de Aqara
├── scripts/
│   └── build_data.py            # CSV + categories.json + editorial.json -> products.json + validación
├── templates/
│   ├── base.html                # cabecera, bloque de manuales, pie
│   ├── index.html
│   ├── category.html
│   ├── product.html
│   ├── 404.html
│   └── partials/
│       ├── product_card.html    # tarjeta discreta para no líderes
│       ├── leader.html          # bloque destacado del líder
│       └── manuals_block.html   # bloque visible de manuales
├── static/
│   ├── css/
│   │   └── app.css              # CSS nativo: @layer + tokens + base + componentes (se edita)
│   └── imgs/
│       ├── semper_card_01.jpg   # fondo de Mini UPS DC
│       ├── semper_card_02.jpg   # fondo de Estación portátil
│       ├── semper_card_03.jpg   # fondo de Bombillo recargable
│       └── semper_card_04.jpg   # fondo de Bombillo smart RGB
├── tests/
│   ├── test_data.py             # invariantes de datos
│   ├── test_catalog.py          # capa de acceso a datos (catalog.py)
│   ├── test_routes.py           # páginas HTML
│   ├── test_api.py              # contrato de la API JSON
│   └── test_accessibility.py    # estructura, alt, foco, ids y contraste AA
└── plan/                        # boceto original; no se modifica
    ├── plan.txt
    └── catalogo-distribuidor-completo-77851744.csv
```

Nota: la ruta real de `modern-web-guidance` es `.agents/skills/modern-web-guidance/` (ruta de compatibilidad que OpenCode descubre) y está anotada en `AGENTS.md`. Se actualiza con `npx modern-web-guidance@latest update`; `skills-lock.json` fija el commit y el hash.

**Responsabilidades:**

- `catalog.py`: carga `data/*.json` y expone `get_categories()`, `get_category(slug)`, `get_leader(category)`, `get_product(sku)`, `get_products(category_slug=None)` y `get_manuals()`. No conoce Flask.
- `app.py`: aplicación Flask, rutas `/`, `/categoria/<slug>`, `/producto/<sku>`, registro del blueprint de `api.py`, manejadores de error y filtro Jinja `usd` para formatear precios (`$40`, `$539,99`, `$1.134`).
- `api.py`: blueprint con prefijo `/api`; serializa lo que devuelve `catalog.py`; no duplica lógica.
- Plantillas: solo presentación; prohibido leer archivos o parsear CSV.
- `static/css/app.css`: hoja única escrita a mano, con capas y tokens; es la fuente de verdad visual y se versiona como código fuente.
- `scripts/build_data.py`: único lugar que lee CSV; usa solo biblioteca estándar (`csv`, `json`, `pathlib`).
- `tests/`: pytest con datos aislados.

**Comandos** (PowerShell, desde la raíz del proyecto):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python scripts\build_data.py

flask --app app run --debug
# o: python app.py

python -m pytest
```

- No hay paso de compilación de CSS: Flask sirve `static/css/app.css` directamente; en desarrollo basta editar el archivo y recargar (con recarga forzada si el navegador cachea).
- Si se inicializa git: ignorar `.venv/`, `__pycache__/` y `.pytest_cache/`; `static/css/app.css` se versiona.

---

## 7. Skills: aprender usándolas en el proyecto

### 7.1 Cómo funcionan las skills en OpenCode

Verificado en https://opencode.ai/docs/skills (2026-12-21):

- Una skill es una carpeta con `SKILL.md` (y opcionalmente `references/`, `assets/`, `scripts/`). El `SKILL.md` lleva frontmatter opcional (`name`, `description`, `metadata.opencode/autoinvoke: false`) y un cuerpo Markdown con instrucciones.
- El **ID** de la skill es el nombre de su carpeta (kebab-case, sensible a mayúsculas): `modern-web-guidance`, `semperlux-ui`.
- **Descubrimiento:**

| Ámbito | Rutas (de menor a mayor precedencia) |
| --- | --- |
| Global | `~/.config/opencode/skills`; compatibilidad `~/.claude/skills`, `~/.agents/skills` |
| Proyecto | `.opencode/skills` en la raíz del proyecto; compatibilidad `.claude/skills`, `.agents/skills` |
| Config | Arreglo `skills` en `opencode.json(c)` para directorios o catálogos HTTP |

- **Carga:** en cada paso el modelo solo ve ID, nombre y descripción; el cuerpo no se gasta hasta que hace falta. El agente la carga llamando la herramienta `skill` con el ID exacto, o usted la invoca escribiendo `@skill-id`. Entonces entran el cuerpo, la carpeta base y una muestra de archivos de apoyo; los archivos de apoyo se leen bajo demanda. Los cambios en `SKILL.md` aplican en vivo (`/reload` fuerza recarga).
- **Diferencias clave:** una skill aporta contexto e instrucciones; un servidor MCP aporta herramientas y datos (será la siguiente etapa de SemperLux). `metadata.opencode/autoinvoke: false` oculta la skill del listado automático pero permite cargarla por ID; los permisos `skill` (`allow`, `ask`, `deny`) controlan su uso.

### 7.2 Modern Web Guidance (la skill que se incorpora)

- **Qué es:** conjunto de skills creado por Google Chrome junto con los equipos de Edge, Firefox y MDN. Según su README (consultado el 2026-12-21) cubre 284 características web y 212 casos de uso reales, con compatibilidad Baseline y fallbacks responsables. Busca alejar a los agentes de patrones antiguos y de JavaScript innecesario, llevándolos a soluciones nativas de la plataforma web.
- **Cómo trabaja:** la skill le indica al agente ejecutar el CLI local:

```bash
npx modern-web-guidance@latest search "consulta"
npx modern-web-guidance@latest retrieve "<id>"
npx modern-web-guidance@latest legacy-scan .
```

  `search` encuentra casos de uso (búsqueda local, sin API externa ni claves) y devuelve IDs y descripciones; el agente recupera (`retrieve`) la guía elegida y la incorpora a su contexto. `legacy-scan` audita el código en busca de patrones anticuados. Las guías incluyen patrones, advertencias y estrategias de compatibilidad.
- **Para SemperLux:** encaja con el objetivo de practicar CSS moderno sin JavaScript propio y sin paso de compilación (D7). Guías útiles previstas: `css`, `responsive-design`, `design-token-reactivity`, `fluid-scaling`, `accessibility`, carga de imágenes y rendimiento. En T8 se puede usar `legacy-scan .` como revisión extra.
- **Requisito de Node (tensión con «sin Node»):** el CLI de MWG se ejecuta con `npx` y exige Node.js 22 o superior; la máquina tiene Node v26.13.0. La regla «sin Node» del boceto se mantiene para la aplicación: sin `package.json`, sin `node_modules` y, tras D7, sin Tailwind ni binarios de compilación. Node se usa únicamente como herramienta externa del agente para consultar MWG; no es una dependencia del proyecto (supuesto D5). Si se prefiere evitar también eso, la alternativa es consultar el catálogo publicado de guías a mano, pero se pierde la búsqueda automática de la skill.
- **Instalación (T1):**
  1. Recomendado: `npx modern-web-guidance@latest install` (asistente interactivo; elegir el paquete genérico `modern-web-guidance`, no `chrome-extensions`). Alternativa: `npx skills add GoogleChrome/modern-web-guidance`.
  2. Verificar que la skill quedó en el proyecto (`.opencode/skills/modern-web-guidance/` o la ruta de compatibilidad que elija el instalador) y que no se crearon `package.json` ni `node_modules` en la raíz.
  3. Anotar la ruta real en `AGENTS.md`, ejecutar `/reload` y confirmar que `modern-web-guidance` aparece entre las skills disponibles; probar una consulta real.
  4. Opcional: `.mwgrc` en la raíz con `{"telemetry": false}` desactiva la telemetría anónima de uso del CLI (nombre del agente, IDs de guías recuperadas y consultas; no los prompts).
- **Baseline:** en `AGENTS.md` se escribe `This project's Baseline target is Baseline Widely available.` (supuesto D6). Sin configuración, MWG asume igualmente Widely available. Niveles: Limited, Newly available y Widely available. Widely available es lo prudente para un público con equipos modestos; `Baseline 2024` permitiría funciones más recientes.
- **Licencias:** código Apache 2.0; guías CC-BY 4.0.

**Borrador de `AGENTS.md`:**

```markdown
# SemperLux — reglas para agentes

- Leer `specifications.md` antes de tocar código; las tareas y los criterios están allí.
- Datos en `data/*.json`; el código nunca lee el CSV en tiempo de ejecución.
- Frontend con CSS moderno nativo en `static/css/app.css`; sin framework, sin paso de compilación y sin Node en la app.
- Tono formal con trato de usted; ver S6 en `specifications.md`.
- Consultar la skill `modern-web-guidance` antes de decidir patrones de HTML/CSS.
- Consultar la skill `semperlux-ui` para cualquier cambio de interfaz o copy.

This project's Baseline target is Baseline Widely available.
```

### 7.3 Skill propia `semperlux-ui` (propuesta P4)

- **Para qué:** capturar en un solo lugar los tokens, el tono, la fuente de datos y los comandos, para que cualquier sesión futura (u otro agente) trabaje igual. Es también el mejor ejercicio para aprender a crear skills. Se redacta siguiendo las reglas de la skill local `skill-creator`: descripción de una línea con palabras disparadoras, cuerpo conciso (objetivo 180–450 tokens), secciones Activation Contract, Hard Rules, Decision Gates, Execution Steps, Output Contract y References, y registro en `AGENTS.md`.
- **Frontmatter propuesto:**

```markdown
---
name: semperlux-ui
description: "Trigger: SemperLux UI, template, CSS, tokens, copy. Build or edit SemperLux pages using project tokens, tone, and data rules."
---
```

- **Contenido previsto:**
  - Activación: cualquier cambio en `templates/`, `static/css/app.css` o copy visible.
  - Reglas: tokens en `@layer tokens` antes de reglas de componentes; sin carrito ni checkout; nunca escribir datos de producto en plantillas (usar `catalog.py`); frases exactas de necesidades y manuales; tono formal de usted; no inventar datos; consultar MWG antes de elegir patrones CSS/HTML.
  - Decisiones: necesidad visual nueva → primero token; copy nuevo → reglas de S6; cambio de datos → `build_data.py` e invariantes.
  - Pasos: leer la sección aplicable de `specifications.md`, cargar/consultar MWG, editar tokens si hace falta, editar plantillas o `app.css`, ejecutar comprobaciones.
  - Salida: archivos tocados, comandos ejecutados con resultado observado y especificaciones S cubiertas.
  - Referencias: `specifications.md`, `AGENTS.md`.

El archivo real vive en `.opencode/skills/semperlux-ui/SKILL.md` (con `license: "UNLICENSED"` hasta que el proyecto tenga licencia propia).

### 7.4 Ruta de aprendizaje

1. **Entender el formato:** leer §7.1 y el ejemplo de §7.3; observar que el ID sale de la carpeta y que el cuerpo solo se carga al usarse.
2. **Instalar MWG (T1):** confirmar que aparece en skills disponibles y pedir una guía de prueba.
3. **Usarla en las tareas de interfaz (T3–T6):** en cada tarea pedir explícitamente consultar Modern Web Guidance antes de decidir layout, tokens o accesibilidad.
4. **Crear `semperlux-ui` (T9):** cargarla con `@semperlux-ui` y comprobar que una sesión nueva sigue los tokens y el tono sin repetir instrucciones.
5. **Opcional:** registrar las skills del proyecto con la skill local `skill-registry` (`.atl/skill-registry.md`).

---

## 8. Plan de implementación (T1–T9)

Sin estimaciones de tiempo. Cada tarea termina cuando se observa su criterio; los commits quedan para cuando exista git.

| ID | Tarea | Specs | Terminado cuando |
| --- | --- | --- | --- |
| T1 | Preparar skills: `AGENTS.md`, instalar `modern-web-guidance`, fijar Baseline; opcional `.mwgrc` | S11 | `AGENTS.md` existe con Baseline; la skill está instalada, visible y responde una consulta; no hay `package.json` ni `node_modules` |
| T2 | Datos: copiar CSV a `data/source/`; escribir `scripts/build_data.py`; redactar `categories.json`, `content.json` y `editorial.json` (kit Aqara temporal); corrección de tildes revisada | S7 | `python scripts\build_data.py` genera `products.json` determinista y reporta invariantes en verde (15 productos, 4/5/3/3, 4 líderes, `sku`, `source_sku` y slug únicos, kit `BOM-SMT-001-KIT` con nota y `data_status: temporary`) |
| T3 | Esqueleto: `catalog.py`, `app.py`, `base.html`, 404; `static/css/app.css` con capas y tokens | S5, S9, S10 | La app arranca; `/` usa la plantilla base; `app.css` sirve los estilos; los tokens existen antes de las reglas de componentes |
| T4 | Inicio por necesidad | S1, S4, S6, S10 | Cuatro entradas exactas en orden con enlaces correctos; revisión a 360 px y de copy |
| T5 | Página de categoría con líder destacado | S2, S4, S6, S10 | Líder grande arriba con precio visible y nota si aplica; resto discreto debajo; conteos correctos; enlaces a ficha |
| T6 | Ficha de producto | S3, S4, S6, S10 | 15 fichas con imagen, marca, modelo, precio y features completas; sin carrito; bloque de manuales visible |
| T7 | API JSON de lectura (`api.py`) | S8 | Los 4 endpoints GET responden JSON y 404 JSON; valores iguales a las páginas |
| T8 | Tests y verificación final | S7, S8, S10 | pytest en verde (datos, rutas, API); revisión responsive y de accesibilidad; `legacy-scan .` de MWG revisado |
| T9 | Skill propia `semperlux-ui` y `README.md` | S12, S13 | La skill carga y está registrada en `AGENTS.md`; el README permite levantar la app desde cero |

Orden recomendado: T1 → T2 → T3 → T4 → T5 → T6 → T7 → T8 → T9. T1 puede ejecutarse en paralelo con T2 si se prefiere.

---

## 9. Decisiones tomadas y supuestos vigentes

D1 y D7 ya están decididos; los demás puntos se implementan según el supuesto salvo objeción antes de empezar la tarea correspondiente.

| # | Tema | Decisión o supuesto | Cómo cambiarla |
| --- | --- | --- | --- |
| D1 | Kit de Aqara T2 | Líder de smart RGB con SKU temporal `BOM-SMT-001-KIT` (origen `BOM-SMT-001`), precio $21,99 y nota «Se vende como kit con hub.», declarado en `data/editorial.json` con `data_status: "temporary"`. No se nombra modelo de hub porque el dato no lo trae. | Entregar SKU, precio y hub reales del kit; se actualiza `editorial.json` y se quita `temporary` |
| D2 | Formato de precios | Valor exacto de la CSV, sin redondeos: prefijo `$`, miles con punto y decimales con coma solo cuando existen (`$40`, `$539,99`, `$1.134`) | Indicar otro formato (p. ej. `$539.99` o redondeo) |
| D3 | Tildes en `features` | `features` se conserva literal; `features_display` corrige solo tildes y mayúsculas con revisión, sin tocar cifras ni advertencias | Mostrar el texto crudo del CSV |
| D4 | Bloque de manuales | Banda informativa visible en todas las páginas dentro de `base.html`, sin enlaces porque no hay URLs | Otra ubicación o agregar URLs de manuales |
| D5 | Node para MWG | Se permite `npx` solo como herramienta del agente para MWG; la app no usa Node | Instalación manual de guías sin CLI |
| D6 | Baseline | `Baseline Widely available` | `Baseline 2024` u otro objetivo |
| D7 | Frontend | CSS moderno nativo con tokens y `@layer`, sin Tailwind ni paso de compilación; contrapartida: no se practica Tailwind en esta entrega | Si se quiere practicar Tailwind después, se agrega con CLI standalone y los mismos tokens en `@theme` |

---

## 10. Verificación y criterios de aceptación

**Comandos de referencia:**

```powershell
python scripts\build_data.py
flask --app app run --debug
# o: python app.py
python -m pytest
# API
curl.exe http://127.0.0.1:5000/api/categories
curl.exe http://127.0.0.1:5000/api/products/MINI-001
curl.exe http://127.0.0.1:5000/api/products/BOM-SMT-001-KIT
```

**Lista de aceptación de la entrega:**

- [ ] `python scripts\build_data.py` genera `data/products.json` y valida las invariantes; el kit de Aqara queda con `sku` `BOM-SMT-001-KIT`, `source_sku` `BOM-SMT-001`, nota y `data_status: "temporary"`.
- [ ] `static/css/app.css` define los tokens de §5 en `@layer tokens` antes de las reglas de componentes; no hay framework, paso de compilación, `package.json`, `node_modules` ni binarios de herramientas.
- [ ] `/` muestra las cuatro entradas por necesidad en el orden del boceto y enlaza a su categoría.
- [ ] Cada categoría muestra al líder destacado con precio en USD visible y el resto debajo, más discreto; smart RGB muestra la nota del kit.
- [ ] Los 15 productos tienen ficha con imagen, marca, modelo, precio y features completas; no existe carrito ni checkout.
- [ ] El bloque de manuales se ve en inicio, categoría y ficha.
- [ ] Cualquier ruta, slug o SKU desconocido muestra la 404 en español con enlace a inicio.
- [ ] La API devuelve los mismos datos que las páginas y 404 JSON cuando corresponde.
- [ ] Revisión responsive (360/768/1280 px), teclado, foco visible, `alt` y contraste AA.
- [ ] `modern-web-guidance` instalada y utilizable; `AGENTS.md` con Baseline; `semperlux-ui` carga correctamente.
- [ ] `pytest` en verde (datos, rutas, API).
- [ ] Revisión de copy según S6: trato de usted, frases completas, sin lujo, sin inventar datos.

---

## 11. Riesgos y observaciones

- **Imágenes externas:** todas las `imagen_url` respondieron el 2026-12-21 con `curl` (200/206). Las 4 de `ecdn6-nc.globalso.com` (Mini UPS) fallan la verificación de certificado con `urllib` de Python, pero cargan con `curl` y certificados de Windows; en el navegador se usan como `src` normal. No se descargan copias en la primera entrega; se requiere internet.
- **Fidelidad del dato:** no eliminar advertencias de `features` (producto descatalogado, bombillos smart sin batería, datos no publicados por el fabricante). No agregar especificaciones ni promesas que no estén en el dato o en el boceto.
- **Kit temporal (D1):** el SKU `BOM-SMT-001-KIT`, la nota y el precio $21,99 son provisionales; el boceto y la CSV no traen el kit real y la búsqueda web quedó bloqueada el 2026-12-21. Está aislado en `data/editorial.json` con `data_status: "temporary"` para reemplazarlo cuando exista el dato del distribuidor.
- **Huecos del boceto:** los manuales no tienen URLs; el nombre real del CSV difiere del que cita el boceto; los precios del boceto están redondeados.
- **Sin Tailwind (D7):** se renuncia a practicar Tailwind en esta entrega; los tokens viven en custom properties y se trasladan sin fricción a Tailwind v4 (`@theme`) si se retoma.
- **Node:** el CLI de MWG exige Node ≥ 22 (instalado v26.13.0). Mantener la regla de que la app no depende de Node; revisar tras instalar que no aparezcan `package.json` ni `node_modules`.
- **Alcance:** no agregar buscador, filtros, carrito ni el servidor MCP en esta entrega, aunque sean tentadores.
- **Rutas en Windows:** usar PowerShell y barras invertidas en los comandos documentados.

---

## 12. Futuro: base para el MCP

Con los datos separados y la API JSON, la siguiente etapa puede ser un servidor MCP de solo lectura que exponga herramientas como listar categorías o necesidades, obtener una categoría con su líder, obtener un producto o buscar por necesidad, apoyado en `/api` o directamente en `catalog.py`. Ese servidor queda fuera de esta primera entrega; aquí solo se prepara el contrato.

---

## 13. Referencias verificadas (2026-12-21)

- Locales: `plan/plan.txt`; `plan/catalogo-distribuidor-completo-77851744.csv` (15 filas, 7 columnas, sin celdas vacías).
- Modern Web Guidance — repositorio y README: https://github.com/GoogleChrome/modern-web-guidance
- Modern Web Guidance — documentación e instalación: https://developer.chrome.com/docs/modern-web-guidance y https://developer.chrome.com/docs/modern-web-guidance/get-started.md.txt
- OpenCode — Skills: https://opencode.ai/docs/skills
- Tailwind CSS — CLI standalone: https://tailwindcss.com/blog/standalone-cli y tema (`@theme`): https://tailwindcss.com/docs/theme. Consultados; no se usan tras la decisión D7.
- Convenciones locales de autoría de skills: skill `skill-creator` instalada en `~/.config/opencode/skills/skill-creator` (paquete global de skills de OpenCode).
