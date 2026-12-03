"""Convert the logo images into KiCad silkscreen footprints (filled rectangles on F.SilkS).

Run with normal Python (needs Pillow):  python make_logo_footprints.py
Writes ucg_parts.pretty/PowerMUX5C_Logo.kicad_mod and ucg_parts.pretty/OSHW_Logo.kicad_mod.
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LIB = os.path.join(HERE, "ucg_parts.pretty")
PIXEL = 0.05  # mm per output pixel (JLC silkscreen minimum line is about 0.15 mm)


def mask_from(path, mode):
    im = Image.open(path)
    if mode == "white_on_black":
        g = im.convert("L")
        m = g.point(lambda v: 255 if v > 128 else 0)
    else:  # coloured artwork on a transparent background
        a = im.convert("RGBA").split()[3]
        m = a.point(lambda v: 255 if v > 128 else 0)
    bbox = m.getbbox()
    return m.crop(bbox)


def footprint(name, path, mode, width_mm, descr):
    m = mask_from(path, mode)
    cols = int(round(width_mm / PIXEL))
    rows = int(round(cols * m.height / m.width))
    src = Image.open(path)
    # resample the cropped greyscale/alpha image, then threshold, for clean edges
    if mode == "white_on_black":
        g = src.convert("L").crop(Image.open(path).convert("L").point(lambda v: 255 if v > 128 else 0).getbbox())
    else:
        g = src.convert("RGBA").split()[3]
        g = g.crop(g.point(lambda v: 255 if v > 128 else 0).getbbox())
    g = g.resize((cols, rows), Image.LANCZOS)
    px = g.load()
    w_mm, h_mm = cols * PIXEL, rows * PIXEL
    x_off, y_off = -w_mm / 2, -h_mm / 2

    rects = []          # (x0, x1, y0, y1) in pixels
    open_r = {}         # (x0, x1) -> start row
    for y in range(rows + 1):
        runs = set()
        if y < rows:
            x = 0
            while x < cols:
                if px[x, y] > 128:
                    s = x
                    while x < cols and px[x, y] > 128:
                        x += 1
                    runs.add((s, x))
                else:
                    x += 1
        for key in list(open_r):
            if key not in runs:
                rects.append((key[0], key[1], open_r.pop(key), y))
        for key in runs:
            open_r.setdefault(key, y)

    polys = []
    for x0, x1, y0, y1 in rects:
        X0, X1 = x_off + x0 * PIXEL, x_off + x1 * PIXEL
        Y0, Y1 = y_off + y0 * PIXEL, y_off + y1 * PIXEL
        polys.append(f'\t(fp_poly (pts (xy {X0:.3f} {Y0:.3f}) (xy {X1:.3f} {Y0:.3f}) (xy {X1:.3f} {Y1:.3f}) (xy {X0:.3f} {Y1:.3f}))'
                     f' (stroke (width 0) (type solid)) (fill yes) (layer "F.SilkS"))')
    body = "\n".join(polys)
    text = f'''(footprint "{name}"
	(version 20241229)
	(generator "pcbnew")
	(layer "F.Cu")
	(descr "{descr} {w_mm:.1f} x {h_mm:.1f} mm, silkscreen only. Generated from {os.path.basename(path)} by make_logo_footprints.py")
	(tags "logo graphic")
	(property "Reference" "G**" (at 0 {-h_mm / 2 - 1:.2f} 0) (layer "F.Fab") (hide yes) (effects (font (size 1 1) (thickness 0.15))))
	(property "Value" "{name}" (at 0 {h_mm / 2 + 1:.2f} 0) (layer "F.Fab") (hide yes) (effects (font (size 1 1) (thickness 0.15))))
	(property "Footprint" "" (at 0 0 0) (layer "F.Fab") (hide yes) (effects (font (size 1.27 1.27))))
	(property "Datasheet" "" (at 0 0 0) (layer "F.Fab") (hide yes) (effects (font (size 1.27 1.27))))
	(property "Description" "" (at 0 0 0) (layer "F.Fab") (hide yes) (effects (font (size 1.27 1.27))))
	(attr board_only exclude_from_pos_files exclude_from_bom)
{body}
)
'''
    out = os.path.join(LIB, name + ".kicad_mod")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"{name}: {w_mm:.1f} x {h_mm:.1f} mm, {len(polys)} rectangles -> {out}")


footprint("PowerMUX5C_Logo", os.path.join(ROOT, "PowerMUX-5C-logo.png"), "white_on_black", 18.0, "PowerMUX 5C logo,")
footprint("OSHW_Logo", os.path.join(ROOT, "oshw-logo.webp"), "alpha", 4.6, "Open source hardware logo,")
