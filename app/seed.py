"""
Datos de ejemplo para AUREA y rutina de poblado.

Inserta colecciones, productos, variantes e imágenes en la base de datos
y dispara la generación de imágenes placeholder asociadas.
"""
from pathlib import Path
from . import database as db
from . import images as imggen

ASSETS = Path(__file__).resolve().parent.parent / "output" / "assets"

# (handle, título, subtítulo, descripción, hero_palette)
COLLECTIONS = [
    ("collares", "Collares", "La línea sobre la piel",
     "Cadenas finas y colgantes que dibujan el escote. Cada pieza nace de un "
     "boceto único en nuestro taller.", "stone"),
    ("anillos", "Anillos", "El gesto cotidiano",
     "Solitarios, sellos y bandas apilables pensados para llevarse cada día "
     "y envejecer con quien los lleva.", "sand"),
    ("pendientes", "Pendientes", "Luz en movimiento",
     "Del aro mínimo al pendiente largo de gala. Geometría y brillo en "
     "equilibrio.", "rose"),
    ("pulseras", "Pulseras", "Alrededor del pulso",
     "Eslabones, joncs y cordones ajustables. Solas o en conjunto.", "olive"),
]

# handle, título, colección, precio, antes, material, glyph, palette, badge,
# featured, descripción, historia
PRODUCTS = [
    ("collar-aurora", "Collar Aurora", "collares", 290, None,
     "Oro de 18k", "ring", "gold", "Novedad", 1,
     "Cadena veneciana con colgante esférico pulido a mano.",
     "Aurora abrió la primera colección de la casa en 2014 y sigue siendo la "
     "pieza más pedida. Su acabado espejo se logra con nueve pasos de pulido."),
    ("collar-eclipse", "Collar Eclipse", "collares", 340, 410,
     "Oro de 18k y ónix", "gem", "ink", "Edición limitada", 1,
     "Disco de ónix engastado sobre cadena fina.",
     "Una sola tirada de 120 piezas numeradas, cada una con su certificado."),
    ("collar-sena", "Collar Sena", "collares", 210, None,
     "Plata de ley", "drop", "stone", None, 1,
     "Gargantilla ajustable con gota lisa.",
     "Inspirada en los puentes del Sena al amanecer."),
    ("collar-lumen", "Collar Lumen", "collares", 260, None,
     "Oro rosa de 14k", "arc", "rose", None, 0,
     "Tres arcos superpuestos que captan la luz al moverse.",
     "El degradado de oros se trabaja pieza a pieza."),

    ("anillo-solis", "Anillo Solís", "anillos", 380, None,
     "Oro de 18k y topacio", "gem", "gold", "Novedad", 1,
     "Solitario de talla cojín sobre banda estrecha.",
     "El topacio se selecciona por su claridad antes del engaste."),
    ("anillo-sello-ore", "Anillo Sello Oré", "anillos", 320, None,
     "Oro de 18k", "ring", "sand", None, 1,
     "Sello ovalado grabable a mano.",
     "Personalizable con iniciales o un motivo del archivo de la casa."),
    ("anillo-jonc", "Anillo Jonc", "anillos", 150, 190,
     "Plata de ley", "arc", "stone", "Rebaja", 0,
     "Banda fina apilable de perfil cuadrado.",
     "Diseñada para combinarse en grupos de tres o cinco."),
    ("anillo-vesper", "Anillo Vésper", "anillos", 290, None,
     "Oro rosa de 14k", "drop", "rose", None, 0,
     "Banda con engaste tensión y piedra en gota.",
     "Un clásico nocturno de la casa."),

    ("pendientes-mira", "Pendientes Mira", "pendientes", 240, None,
     "Oro de 18k", "drop", "gold", "Novedad", 1,
     "Pendiente largo con gota facetada.",
     "Su movimiento sigue el gesto de quien lo lleva."),
    ("pendientes-aro-lume", "Aros Lume", "pendientes", 170, None,
     "Oro de 14k", "ring", "sand", None, 1,
     "Aro medio de sección redonda, ligero.",
     "El aro de diario por excelencia."),
    ("pendientes-onda", "Pendientes Onda", "pendientes", 200, 250,
     "Plata de ley", "arc", "stone", "Rebaja", 0,
     "Trepador con tres ondas graduadas.",
     "Abraza el lóbulo sin necesidad de cierre trasero."),
    ("pendientes-noir", "Pendientes Noir", "pendientes", 260, None,
     "Oro de 18k y ónix", "gem", "ink", None, 0,
     "Botón de ónix con halo pulido.",
     "Sobriedad absoluta para la noche."),

    ("pulsera-rivage", "Pulsera Rivage", "pulseras", 220, None,
     "Oro de 18k", "arc", "gold", "Novedad", 1,
     "Jonc rígido con apertura oculta.",
     "El cierre invisible mantiene la línea limpia del aro."),
    ("pulsera-cord", "Pulsera Cord", "pulseras", 120, None,
     "Cordón y plata", "drop", "olive", None, 1,
     "Cordón ajustable con cuenta de plata.",
     "Resistente al agua, pensada para no quitársela."),
    ("pulsera-maille", "Pulsera Maille", "pulseras", 280, 330,
     "Plata de ley", "ring", "stone", "Rebaja", 0,
     "Cadena de eslabón aplanado.",
     "Caída fluida y peso reconfortante en la muñeca."),
    ("pulsera-duna", "Pulsera Duna", "pulseras", 195, None,
     "Oro rosa de 14k", "gem", "rose", None, 0,
     "Tenis fina con piedras incoloras.",
     "Brillo continuo sin estridencia."),
]

# Variantes por colección (option_name, [valores])
VARIANT_SETS = {
    "anillos": ("Talla", ["48", "50", "52", "54", "56"]),
    "pulseras": ("Largo", ["16 cm", "17 cm", "18 cm"]),
    "collares": ("Largo", ["40 cm", "42 cm", "45 cm"]),
    "pendientes": ("Acabado", ["Pulido", "Satinado"]),
}


def seed(reset=True):
    ASSETS.mkdir(parents=True, exist_ok=True)
    conn = db.init_db(reset=reset)
    cur = conn.cursor()

    col_ids = {}
    for pos, (handle, title, subtitle, desc, palette) in enumerate(COLLECTIONS):
        hero_name = f"hero-{handle}.jpg"
        imggen.make_banner_image(ASSETS / hero_name, palette)
        cur.execute(
            "INSERT INTO collections (handle,title,subtitle,description,hero_image,position)"
            " VALUES (?,?,?,?,?,?)",
            (handle, title, subtitle, desc, f"assets/{hero_name}", pos),
        )
        col_ids[handle] = cur.lastrowid

    for pos, p in enumerate(PRODUCTS):
        (handle, title, col, price, compare, material, glyph, palette,
         badge, featured, desc, story) = p
        cur.execute(
            "INSERT INTO products (handle,title,collection_id,price,compare_at_price,"
            "material,description,story,badge,featured,position) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (handle, title, col_ids[col], price, compare, material, desc, story,
             badge, featured, pos),
        )
        pid = cur.lastrowid

        # dos imágenes por producto (para el swap al pasar el cursor)
        img_a = f"{handle}.jpg"
        img_b = f"{handle}-b.jpg"
        imggen.make_product_image(ASSETS / img_a, palette, glyph, title)
        alt_palette = {"gold": "sand", "ink": "stone", "rose": "wine",
                       "sand": "gold", "stone": "olive", "olive": "stone",
                       "wine": "rose"}.get(palette, "stone")
        imggen.make_product_image(ASSETS / img_b, alt_palette, glyph, material)
        for ipos, (src, alt) in enumerate([(img_a, title), (img_b, f"{title} — detalle")]):
            cur.execute(
                "INSERT INTO product_images (product_id,src,alt,position) VALUES (?,?,?,?)",
                (pid, f"assets/{src}", alt, ipos),
            )

        opt_name, values = VARIANT_SETS[col]
        for vpos, val in enumerate(values):
            cur.execute(
                "INSERT INTO variants (product_id,option_name,value,available,position)"
                " VALUES (?,?,?,?,?)",
                (pid, opt_name, val, 1, vpos),
            )

    conn.commit()
    n_p = conn.execute("SELECT COUNT(*) c FROM products").fetchone()["c"]
    n_c = conn.execute("SELECT COUNT(*) c FROM collections").fetchone()["c"]
    conn.close()
    print(f"  · {n_c} colecciones, {n_p} productos insertados")
    return n_c, n_p


if __name__ == "__main__":
    seed()
