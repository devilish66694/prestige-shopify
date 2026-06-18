#!/usr/bin/env python3
"""
build.py — Generador estático de AUREA.

Flujo:
  1. Crea y puebla la base de datos SQLite (app.seed).
  2. Genera imágenes hero/editorial adicionales (PIL).
  3. Lee el catálogo y renderiza HTML/CSS/JS estático en ./output con Jinja2.

Uso:
  python build.py            # construye todo en ./output
  python -m http.server -d output 8000   # para previsualizar
"""
import json
import shutil
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app import database as db
from app import seed as seeder
from app import images as imggen

ROOT = Path(__file__).resolve().parent
TEMPLATES = ROOT / "templates"
STATIC = ROOT / "static"
OUTPUT = ROOT / "output"
ASSETS = OUTPUT / "assets"


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def money(value) -> str:
    """Formatea un importe al estilo español: 1.290,00 €."""
    if value is None:
        return ""
    entero, dec = f"{value:,.2f}".split(".")
    entero = entero.replace(",", ".")  # separador de miles -> punto
    return f"{entero},{dec} €"


def to_dict(row):
    return {k: row[k] for k in row.keys()}


def hydrate_product(conn, row):
    """Convierte una fila de producto en un dict enriquecido para las plantillas."""
    p = to_dict(row)
    imgs = [to_dict(i) for i in db.images_for_product(conn, p["id"])]
    variants = [to_dict(v) for v in db.variants_for_product(conn, p["id"])]
    coll = conn.execute(
        "SELECT title FROM collections WHERE id = ?", (p["collection_id"],)
    ).fetchone()

    p["images"] = imgs
    p["variants"] = variants
    p["option_name"] = variants[0]["option_name"] if variants else "Opción"
    p["collection_title"] = coll["title"] if coll else ""
    p["price_fmt"] = money(p["price"])
    p["price_fmt_compare"] = money(p["compare_at_price"])
    p["add_payload"] = json.dumps({
        "handle": p["handle"],
        "title": p["title"],
        "price": p["price"],
        "image": p["images"][0]["src"] if imgs else "",
        "requiresVariant": True,
    }, ensure_ascii=False)
    return p


# ---------------------------------------------------------------------------
# Construcción
# ---------------------------------------------------------------------------
def build():
    print("AUREA — generador estático")
    print("· Poblando base de datos e imágenes de producto…")
    seeder.seed(reset=True)

    # Limpia salida (preserva assets ya generados por el seed)
    for child in OUTPUT.iterdir() if OUTPUT.exists() else []:
        if child.name == "assets":
            continue
        shutil.rmtree(child) if child.is_dir() else child.unlink()
    OUTPUT.mkdir(exist_ok=True)
    ASSETS.mkdir(exist_ok=True)

    print("· Generando hero y banda editorial…")
    imggen.make_hero_image(ASSETS / "hero-home.jpg", "stone", 2000, 1000)
    imggen.make_banner_image(ASSETS / "editorial.jpg", "sand", 1400, 1000)

    print("· Copiando estáticos (CSS/JS)…")
    if (OUTPUT / "static").exists():
        shutil.rmtree(OUTPUT / "static")
    shutil.copytree(STATIC, OUTPUT / "static")

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES)),
        autoescape=select_autoescape(["html"]),
    )

    conn = db.get_connection()
    year = datetime.now().year

    # --- Datos comunes ---
    collections = []
    for c in db.all_collections(conn):
        cd = to_dict(c)
        cd["count"] = len(db.products_in_collection(conn, cd["id"]))
        collections.append(cd)

    featured = [hydrate_product(conn, p) for p in db.featured_products(conn, 8)]

    def render(template, out_relpath, rel, **ctx):
        html = env.get_template(template).render(
            rel=rel, year=year, collections=collections, **ctx
        )
        dest = OUTPUT / out_relpath
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html, encoding="utf-8")
        return out_relpath

    pages = []

    # Inicio
    pages.append(render("index.html", "index.html", "",
                        page="home", featured=featured))

    # Índice de colecciones
    pages.append(render("collections.html", "collections.html", "",
                        page="collections"))

    # Sobre la maison
    pages.append(render("about.html", "about.html", "", page="about"))

    # Páginas de colección (un nivel de profundidad -> rel "../")
    for c in db.all_collections(conn):
        prods = [hydrate_product(conn, p)
                 for p in db.products_in_collection(conn, c["id"])]
        pages.append(render("collection.html", f"collection/{c['handle']}.html",
                            "../", page="collection",
                            collection=to_dict(c), products=prods))

    # Páginas de producto (un nivel -> rel "../")
    all_p = db.all_products(conn)
    for row in all_p:
        p = hydrate_product(conn, row)
        related = [hydrate_product(conn, r)
                   for r in db.products_in_collection(conn, p["collection_id"])
                   if r["handle"] != p["handle"]][:4]
        pages.append(render("product.html", f"product/{p['handle']}.html",
                            "../", p=p, related=related))

    # Checkout y confirmación (raíz)
    pages.append(render("checkout.html", "checkout.html", "", page="checkout"))
    pages.append(render("confirmation.html", "confirmacion.html", "",
                        page="confirmation"))

    conn.close()

    print(f"· {len(pages)} páginas generadas en {OUTPUT}/")
    print("\nListo. Previsualiza con:")
    print("    python -m http.server -d output 8000")
    print("    → http://localhost:8000")


if __name__ == "__main__":
    build()
