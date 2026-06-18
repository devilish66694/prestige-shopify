"""
Genera imágenes placeholder originales (degradados duotono + glifo de línea)
para que la tienda se vea intencionada y funcione totalmente offline.

No se usa ningún recurso de terceros: cada imagen se dibuja con PIL.
"""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

# Paletas duotono por tipo de pieza (top -> bottom)
PALETTES = {
    "sand":   ((243, 238, 228), (214, 198, 176)),
    "rose":   ((238, 224, 224), (206, 170, 168)),
    "stone":  ((230, 230, 226), (188, 186, 182)),
    "olive":  ((228, 228, 214), (176, 178, 150)),
    "ink":    ((40, 40, 46),     (88, 78, 86)),
    "wine":   ((232, 214, 214), (150, 86, 100)),
    "gold":   ((240, 230, 210), (198, 168, 116)),
}

GLYPHS = ("ring", "gem", "drop", "arc")


def _font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _vertical_gradient(w, h, top, bottom):
    base = Image.new("RGB", (w, h), top)
    draw = ImageDraw.Draw(base)
    for y in range(h):
        t = y / max(h - 1, 1)
        # ease para un degradado más suave
        t = t * t * (3 - 2 * t)
        r = int(top[0] + (bottom[0] - top[0]) * t)
        g = int(top[1] + (bottom[1] - top[1]) * t)
        b = int(top[2] + (bottom[2] - top[2]) * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    return base


def _line_color(palette_name):
    return (60, 54, 50) if palette_name != "ink" else (226, 214, 200)


def _draw_glyph(draw, glyph, cx, cy, scale, color):
    lw = max(2, int(scale * 0.018))
    s = scale
    if glyph == "ring":
        draw.ellipse([cx - s, cy - s, cx + s, cy + s], outline=color, width=lw)
        draw.ellipse([cx - s * 0.62, cy - s * 0.62, cx + s * 0.62, cy + s * 0.62],
                     outline=color, width=lw)
    elif glyph == "gem":
        pts = [(cx, cy - s), (cx + s, cy - s * 0.25), (cx + s * 0.55, cy + s),
               (cx - s * 0.55, cy + s), (cx - s, cy - s * 0.25)]
        draw.polygon(pts, outline=color, width=lw)
        draw.line([(cx - s, cy - s * 0.25), (cx + s, cy - s * 0.25)], fill=color, width=lw)
        draw.line([(cx, cy - s), (cx, cy + s)], fill=color, width=lw)
    elif glyph == "drop":
        draw.ellipse([cx - s * 0.7, cy - s * 0.2, cx + s * 0.7, cy + s], outline=color, width=lw)
        draw.line([(cx, cy - s), (cx - s * 0.7, cy + s * 0.1)], fill=color, width=lw)
        draw.line([(cx, cy - s), (cx + s * 0.7, cy + s * 0.1)], fill=color, width=lw)
    else:  # arc
        for i in range(3):
            r = s * (1 - i * 0.28)
            draw.arc([cx - r, cy - r, cx + r, cy + r], 200, 340, fill=color, width=lw)


def make_product_image(path, palette_name, glyph, label, w=900, h=1125):
    top, bottom = PALETTES.get(palette_name, PALETTES["sand"])
    img = _vertical_gradient(w, h, top, bottom)
    draw = ImageDraw.Draw(img)
    color = _line_color(palette_name)
    _draw_glyph(draw, glyph, w // 2, int(h * 0.42), int(min(w, h) * 0.20), color)
    # etiqueta inferior discreta
    font = _font(int(w * 0.032))
    text = label.upper()
    tb = draw.textbbox((0, 0), text, font=font)
    tw = tb[2] - tb[0]
    draw.text(((w - tw) / 2, h * 0.82), text, font=font, fill=color)
    # marco fino interior
    m = int(w * 0.05)
    draw.rectangle([m, m, w - m, h - m], outline=color, width=1)
    img.save(path, "JPEG", quality=88)


def make_hero_image(path, palette_name, w=2000, h=1100):
    top, bottom = PALETTES.get(palette_name, PALETTES["stone"])
    img = _vertical_gradient(w, h, top, bottom)
    draw = ImageDraw.Draw(img)
    color = _line_color(palette_name)
    # motivo de arcos concéntricos desplazado a la derecha
    cx, cy = int(w * 0.72), int(h * 0.5)
    for i in range(6):
        r = int(min(w, h) * (0.18 + i * 0.07))
        draw.arc([cx - r, cy - r, cx + r, cy + r], 0, 360, fill=color, width=2)
    img.save(path, "JPEG", quality=86)


def make_banner_image(path, palette_name, w=1600, h=900):
    make_hero_image(path, palette_name, w, h)


if __name__ == "__main__":
    out = Path("/tmp/img_test")
    out.mkdir(exist_ok=True)
    make_product_image(out / "p.jpg", "gold", "ring", "Collar Aurora")
    make_hero_image(out / "hero.jpg", "stone")
    print("ok")
