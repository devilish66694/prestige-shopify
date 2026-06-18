# AUREA — generador de tienda en Python

Clon funcional de una tienda online de estética editorial premium (en el espíritu
de temas como *Prestige*), construido **íntegramente con Python** que genera un
sitio estático **HTML / CSS / JS**. Incluye **base de datos SQLite** y un
**checkout simulado** completo.

> Implementación original: el código, los estilos, los textos y las imágenes
> (generadas con Pillow) son propios. No reutiliza recursos ni código de ningún
> tema comercial; solo reproduce las *convenciones de diseño* del género.

## Qué incluye

- **Generador estático** (`build.py`) que lee el catálogo de SQLite y renderiza
  el sitio con Jinja2.
- **Base de datos** (`store.db`) con colecciones, productos, variantes, imágenes
  y tabla de pedidos.
- **16 productos** en **4 colecciones**, con datos de ejemplo.
- **Páginas**: inicio, índice de colecciones, página de colección (con orden),
  página de producto (galería, variantes, acordeón, relacionados), checkout,
  confirmación y "La maison".
- **Carrito** persistente (localStorage) con *drawer* lateral animado, contador,
  control de cantidades y cálculo de envío.
- **Checkout simulado**: validación de formulario, resumen, número de pedido y
  pantalla de confirmación. No se envía ningún dato a ningún servidor.
- **Imágenes placeholder** generadas con Pillow (degradados duotono + glifos),
  por lo que la tienda funciona **100 % offline**.
- Diseño **responsive**, accesible (focus visible, `prefers-reduced-motion`).

## Requisitos

- Python 3.9+
- `pip install -r requirements.txt`  (Jinja2 y Pillow)

## Uso

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Generar la tienda en ./output
python build.py

# 3. Previsualizar (sirve desde la raíz de output)
python -m http.server -d output 8000
# Abre http://localhost:8000
```

Para regenerar todo desde cero (incluida la base de datos y las imágenes),
simplemente vuelve a ejecutar `python build.py`.

## Estructura

```
prestige_clone/
├── build.py                 # generador estático (punto de entrada)
├── requirements.txt
├── store.db                 # SQLite (se crea al construir)
├── app/
│   ├── database.py          # esquema y consultas
│   ├── seed.py              # datos de ejemplo + poblado
│   └── images.py            # imágenes placeholder con Pillow
├── templates/               # plantillas Jinja2
│   ├── base.html
│   ├── index.html  collection.html  collections.html
│   ├── product.html  checkout.html  confirmation.html  about.html
│   └── partials/  (header, footer, drawer, card)
├── static/
│   ├── css/style.css
│   └── js/  (cart.js, checkout.js, site.js)
└── output/                  # sitio generado (HTML/CSS/JS + assets)
```

## Cómo adaptarlo

- **Catálogo**: edita las listas `COLLECTIONS`, `PRODUCTS` y `VARIANT_SETS` en
  `app/seed.py` y reconstruye.
- **Marca y textos**: las plantillas de `templates/` y los parciales contienen
  todos los textos y el nombre de la tienda.
- **Diseño**: los *tokens* (color, tipografías, medidas) están al inicio de
  `static/css/style.css`, en `:root`.
- **Imágenes reales**: sustituye los `.jpg` de `output/assets/` por fotos reales
  manteniendo los nombres, o cambia `app/images.py` por tu propia fuente.
- **Backend real**: la tabla `orders` de `database.py` ya modela los pedidos;
  conecta el formulario del checkout a un servidor (Flask/FastAPI) para
  persistirlos en lugar de simularlos en el navegador.

## Notas

Es una demo educativa: los pagos no son reales y ningún dato sale del navegador.
