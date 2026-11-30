"""Rysuje zrzut base/assets/tiles.png.

Off-device podglad base/screens/tiles.yaml, w natywnym 320x240 i fontami
urzadzenia - jak gen_calendar_png.py, z tym samym zastrzezeniem: to nie jest
emulator LVGL, metryki tekstu roznia sie o piksel. Kolory czyta z pakietu,
geometrie bierze z gen_tiles.py, wiec uklad jest ten sam, ktory liczy lambda.

Przyklad jest po angielsku (publiczne README): lazienka z pieciu kafelkow, czyli
uklad 3 + 2. Dwa zapalone.

Wymaga Pillow i fontow w .esphome/font (zbuduj cokolwiek raz).

Uzycie:
    python scripts/gen_tiles_png.py
"""
import os

from PIL import Image, ImageDraw, ImageFont

from gen_climate import CORE, REPO, font_cache, gfont, rgb, subs
from gen_notify_shopping import resolve
import gen_tiles as g

TILES = os.path.join(REPO, "base", "screens", "tiles.yaml")
ASSETS = os.path.join(REPO, "base", "assets")
W, H = 320, 240

# (etykieta, ikona, zapalony)
SAMPLE = [
    ("Pump", "\U000F058F", True),        # water-pump
    ("Lights", "\U000F0335", False),     # lightbulb
    ("Fan", "\U000F0210", False),        # fan
    ("Towel rail", "\U000F0438", True),  # radiator
    ("Morning", "\U000F03D8", False),    # palette (a scene)
]


def mdi_font(cache, size):
    probe = SAMPLE[0][1]
    for d in sorted(os.listdir(cache)):
        p = os.path.join(cache, d, "font.ttf")
        if not os.path.exists(p):
            continue
        f = ImageFont.truetype(p, size)
        bb = f.getbbox(probe)
        if bb and bb[2] > bb[0] and bb[3] > bb[1]:
            return f
    raise SystemExit("Brak webfontu Material Design Icons w %s" % cache)


def layout(n):
    """To samo, co lambda w on_boot pakietu."""
    tall = n <= 3
    top = n if tall else (2 if n == 4 else 3)
    out = []
    for k in range(n):
        row = 0 if k < top else 1
        cols = top if row == 0 else n - top
        col = k if row == 0 else k - top
        x = (2 * col - (cols - 1)) * g.PITCH // 2
        y = g.TALL_Y if tall else g.SHORT_ROW_Y[row]
        h = g.TALL_H if tall else g.SHORT_H
        iy = g.TALL_ICON_Y if tall else g.SHORT_ICON_Y
        ly = g.TALL_LABEL_Y if tall else g.SHORT_LABEL_Y
        out.append((x, y, h, iy, ly))
    return out


def main():
    cache = font_cache()
    s = resolve(subs(TILES), subs(CORE))
    img = Image.new("RGB", (W, H), rgb(s["tiles_bg_color"]))
    d = ImageDraw.Draw(img)
    f_small, f_icon = gfont(cache, 15), mdi_font(cache, 38)
    r = int(s["tiles_tile_radius"])

    d.text((W // 2, 10), s["tiles_title"], font=f_small, anchor="mt", fill=rgb(s["tiles_title_color"]))

    for (label, icon, on), (x, y, h, iy, ly) in zip(SAMPLE, layout(len(SAMPLE))):
        cx, cy = W // 2 + x, H // 2 + y
        box = (cx - g.TILE_W // 2, cy - h // 2, cx + g.TILE_W // 2 - 1, cy + h // 2 - 1)
        d.rounded_rectangle(box, radius=r, fill=rgb(s["tiles_tile_on_color" if on else "tiles_tile_off_color"]))
        d.text((cx, cy + iy), icon, font=f_icon, anchor="mm",
               fill=rgb(s["tiles_icon_on_color" if on else "tiles_icon_off_color"]))
        d.text((cx, cy + ly), label, font=f_small, anchor="mm", fill=rgb(s["tiles_label_color"]))

    img.save(os.path.join(ASSETS, "tiles.png"))
    print("tiles.png ->", ASSETS)


if __name__ == "__main__":
    main()
