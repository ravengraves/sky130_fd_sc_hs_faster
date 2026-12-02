#!/usr/bin/env python3
"""Layout pictures and pin-access counts of the 34 cells, stock against this library, drawn with SolfEDA.

  python python/render_cells.py --stock STOCK_RELEASE [--release RELEASE] [--out DIR] [--cells a,b,...]

For each cell it renders, with SolfEDA's `render` and the same settings for both pictures of a pair:

  stock     `CellIR.from_library(<stock cell>)`, SolfEDA's bundled copy of SkyWater's layout (nand2_12 and
            nand2_16 are compared with stock nand2_8)
  ours      the cell as this folder's generator builds it (`<cell>.py`, its RELEASED options)

into DIR (default: docs/figures):

  layout/<cell>_pair.png                                 the README picture: stock and ours at one scale,
                                                        captioned, cropped to the cells, no axes or legend; side by
                                                        side, or stacked (stock above) where side by side would be
                                                        wider than MAX_ASPECT:1; PAIR_W px wide
  layout/<cell>_new.png                                  for a new cell (no stock cell of its name: nand2_12,
                                                        nand2_16), the cell alone at PAIR_W px, captioned "New cell"
  layout/legend.png                                      the layer colours, shown once above the README pictures
  layout/full/<cell>_stock.svg, layout/full/<cell>_ours.svg   the same pictures in full, as SVG, with axes and legend
  pin_access.json                                        access points per signal pin, stock and ours

Pin access. For an li1 pin: the number of mcon positions (10 nm grid) at which a router can drop a contact with a
met1 pad that keeps 0.14 um from every other met1 shape of the cell; `python/pinaccess.py` (from the base kit),
run on the cell LEF (STOCK_RELEASE/tech for stock, RELEASE/lef for ours). SolfEDA's own count from the layout
(`CellIR.pin_access`) is recorded beside it; the two agree except where a LEF pin shape differs from the layout. A pin already on met1 (only in this library's cells) is reached on met1
directly, which SolfEDA reports as `direct` with no count, and so does this table. A via1 count inside the pin's
met1 is not used: a via1 needs 0.26 um of met1 around it and these met1 pins are 0.23 um wide bars, so it would be
0 by construction although a router connects to them on met1. The pictures outline in magenta the area where an
li1 pin's contacts can go, labelled with the pin and its count.

Needs SolfEDA (python/README.md), Pillow and the stock kit release (for the stock LEF).
"""
import argparse
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))          # the cell scripts and pinaccess.py

PREFIX = "sky130_fd_sc_hs__"
NEW = {"nand2_12": "nand2_8", "nand2_16": "nand2_8"}
LAYERS = ("nwell", "diff", "tap", "poly", "licon", "li1", "li1.pin", "mcon", "met1", "met1.pin", "via", "met2",
          "boundary")
FULL_SCALE = 0.25                 # px per nm in the SVG
PAIR_W = 1600                     # width of a pair picture, px (shown at the README's full width, 830 to 1000 px)
HALF_H = 700                      # largest height of one cell picture, px
GAP = 40                          # between the two halves, px
MAX_ASPECT = 2.5                  # side by side up to this width : height, else stacked
FONT_PX = 30                      # pin labels and access counts (about 16 px at README width)
CAPTION_PX = 40
CROP_NM = 100                     # margin around the cell boundary


def cells():
    return sorted(p.stem for p in HERE.glob("[a-z]*.py") if p.stem not in ("render_cells", "pinaccess"))


def ours(cell):
    module = importlib.import_module(cell)
    return module.build(name=PREFIX + cell, **module.RELEASED)


def stock(ref, kit):
    from solfeda import CellIR

    try:
        return CellIR.from_library(ref)
    except Exception:            # not in the bundled archive: the kit's GDS and CDL
        return CellIR.from_release(ref, release=kit)


def li1_access(macro, pin):
    import pinaccess

    return pinaccess.access_points(macro, pin)


def access(cell, macro):
    """{pin: (layer, count, marker boxes in nm)} for the signal pins of a LEF macro."""
    import klayout.db as db

    out = {}
    for pin, (use, rects) in sorted(macro["pins"].items()):
        if use in ("POWER", "GROUND") or not rects:
            continue
        pts = li1_access(macro, pin)
        if pts is None:
            out[pin] = ("met1", None, [])
            continue
        region = db.Region()
        for x, y in pts:
            x0, y0 = round(x * 1000), round(y * 1000)
            region.insert(db.Box(x0, y0, x0 + 170, y0 + 170))
        boxes = sorted((p.bbox() for p in region.merged().each()), key=lambda b: (b.bottom, b.left))
        out[pin] = ("li1", len(pts), [(b.left, b.bottom, b.right, b.top) for b in boxes])
    return out


def markers(acc):
    mk = []
    for pin, (layer, count, boxes) in acc.items():
        for i, box in enumerate(boxes):
            mk.append(("%s %d" % (pin, count) if i == 0 else "", box))
    return mk


def _styles(cell):
    """{style name: (fill, line)} and {(layer, purpose): style} of LAYERS, back to front."""
    styles = {k: v for k, v in cell.process.styles.items() if v[0] in LAYERS}
    return dict(sorted(styles.items(), key=lambda kv: kv[1][3]))


def _font(size):
    from PIL import ImageFont

    return ImageFont.load_default(size=size)


def thumbnail(cell, scale, mk):
    """The README picture: the cell's boundary plus CROP_NM, every LAYERS shape, labels and the pin-access markers
    (magenta) with their counts; no axes, no legend (layout/legend.png)."""
    from PIL import Image, ImageDraw

    b = cell.boundary
    x0, y0, x1, y1 = b.x0 - CROP_NM, b.y0 - CROP_NM, b.x1 + CROP_NM, b.y1 + CROP_NM
    w, h = round((x1 - x0) * scale), round((y1 - y0) * scale)
    px = lambda x, y: ((x - x0) * scale, (y1 - y) * scale)
    image = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    styles = _styles(cell)
    for key, (name, fill, line, _) in styles.items():      # one overlay per layer, back to front
        rects = [r for r in cell.rectangles if (r.layer, r.purpose) == key]
        if not rects:
            continue
        layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer)
        for r in rects:
            (l, top), (rt, bot) = px(r.box.x0, r.box.y1), px(r.box.x1, r.box.y0)
            draw.rectangle([l, top, rt, bot], fill=fill if fill[3] else None, outline=line, width=2)
            if cell.process.cut_of(r) is not None:
                draw.line([l, top, rt, bot], fill=line, width=2)
                draw.line([l, bot, rt, top], fill=line, width=2)
        image = Image.alpha_composite(image, layer)
    layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for _, box in mk:
        (l, top), (rt, bot) = px(box[0], box[3]), px(box[2], box[1])
        draw.rectangle([l, top, rt, bot], fill=(255, 0, 255, 60), outline=(255, 0, 255, 255), width=3)
    image = Image.alpha_composite(image, layer)
    draw = ImageDraw.Draw(image)
    font = _font(FONT_PX)
    layers = {k[0] for k in styles}
    texts = [(lab.origin, lab.text, (0, 0, 0, 255)) for lab in cell.labels if lab.layer in layers]
    texts += [((box[0], box[3]), text, (200, 0, 200, 255)) for text, box in mk if text]
    for (x, y), text, color in texts:
        u, v = px(x, y)
        anchor = "mm" if color[0] == 0 else "lb"       # pin labels centred; access counts above their marker
        box = draw.textbbox((u, v), text, font=font, anchor=anchor)
        shift = min(0, w - 2 - box[2]) - min(0, box[0] - 2)          # keep the text inside the picture
        u, box = u + shift, (box[0] + shift, box[1], box[2] + shift, box[3])
        draw.rectangle(box, fill=(255, 255, 255, 200))
        draw.text((u, v), text, fill=color, font=font, anchor=anchor)
    return image.convert("RGB")


def save_png(image, path):
    from PIL import Image

    image.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)


def pair_layout(widest, tallest):
    """(stacked, scale) of a pair picture for cells up to widest x tallest nm (crop included)."""
    side = min((PAIR_W - GAP) / 2 / widest, HALF_H / tallest)
    if PAIR_W / (side * tallest + 1.5 * CAPTION_PX) <= MAX_ASPECT:
        return False, side
    return True, min(PAIR_W / widest, HALF_H / tallest)


def pair_picture(stock_im, ours_im, path, stacked, captions=("Original (stock)", "New (B2.5)")):
    """Both cell pictures under their captions: side by side (together, centred) or stacked."""
    from PIL import Image, ImageDraw

    cap = round(1.5 * CAPTION_PX)
    ims = (stock_im, ours_im)
    if stacked:
        cells = [(0, i * (cap + stock_im.height + GAP), PAIR_W) for i in range(2)]
        height = 2 * cap + stock_im.height + ours_im.height + GAP
    else:
        x = max(0, (PAIR_W - stock_im.width - GAP - ours_im.width) // 2)    # the two halves together, centred
        cells = [(x, 0, stock_im.width), (x + stock_im.width + GAP, 0, ours_im.width)]
        height = cap + max(im.height for im in ims)
    image = Image.new("RGB", (PAIR_W, height), (255, 255, 255))
    draw = ImageDraw.Draw(image)
    for (x, y, width), im, caption in zip(cells, ims, captions):
        draw.text((x + width // 2, y + cap // 2), caption, fill=(0, 0, 0), font=_font(CAPTION_PX), anchor="mm")
        image.paste(im, (x + (width - im.width) // 2, y + cap))
    save_png(image, path)


def single_picture(im, path, caption="New cell"):
    """One cell picture under its caption, centred, PAIR_W px wide."""
    from PIL import Image, ImageDraw

    cap = round(1.5 * CAPTION_PX)
    image = Image.new("RGB", (PAIR_W, cap + im.height), (255, 255, 255))
    ImageDraw.Draw(image).text((PAIR_W // 2, cap // 2), caption, fill=(0, 0, 0), font=_font(CAPTION_PX), anchor="mm")
    image.paste(im, ((PAIR_W - im.width) // 2, cap))
    save_png(image, path)


def legend(cell, path):
    """layout/legend.png: one swatch per layer of LAYERS, in the pictures' colours, plus the pin-access marker."""
    from PIL import Image, ImageDraw

    items = [(name, fill, line) for name, fill, line, _ in _styles(cell).values()]
    items.append(("pin access", (255, 0, 255, 60), (255, 0, 255, 255)))
    font = _font(FONT_PX)
    sw, gap = 2 * FONT_PX, FONT_PX
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    widths = [sw + gap // 2 + round(probe.textlength(n, font=font)) + gap for n, _, _ in items]
    row_h, max_w = round(1.6 * FONT_PX), PAIR_W
    places, x, y = [], 0, 0
    for wd in widths:
        if x and x + wd > max_w:
            x, y = 0, y + row_h
        places.append((x, y))
        x += wd
    image = Image.new("RGBA", (max(px + wd for (px, _), wd in zip(places, widths)), y + row_h), (255, 255, 255, 255))
    for (name, fill, line), (x, y) in zip(items, places):
        layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).rectangle([x, y + 6, x + sw, y + row_h - 6], fill=fill if fill[3] else None,
                                        outline=line, width=2)
        image = Image.alpha_composite(image, layer)
        ImageDraw.Draw(image).text((x + sw + gap // 2, y + row_h // 2), name, fill=(0, 0, 0, 255), font=font,
                                   anchor="lm")
    save_png(image.convert("RGB"), path)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--stock", required=True, help="release folder of the unmodified kit (its cell LEF)")
    ap.add_argument("--release", default=str(ROOT), help="this library (default: the repository)")
    ap.add_argument("--out", default=str(ROOT / "docs/figures"))
    ap.add_argument("--cells", default=",".join(cells()))
    a = ap.parse_args()
    import pinaccess

    out = Path(a.out)
    for d in ("layout", "layout/full"):
        (out / d).mkdir(parents=True, exist_ok=True)
    stock_lef = pinaccess.macros((Path(a.stock) / "tech/sky130_fd_sc_hs_cells.lef").read_text())
    ours_lef = pinaccess.macros((Path(a.release) / "lef/sky130_fd_sc_hs_cells.lef").read_text())
    path = out / "pin_access.json"
    record = json.loads(path.read_text()) if path.exists() else {}
    for cell in a.cells.split(","):
        ref = NEW.get(cell, cell)
        pair = {"stock": stock(ref, a.stock), "ours": ours(cell)}
        acc = {"stock": access(pair["stock"], stock_lef[PREFIX + ref]), "ours": access(pair["ours"], ours_lef[PREFIX + cell])}
        solfeda_counts = {}                      # SolfEDA's own li1 count, from the layout rather than the LEF
        for side in ("stock", "ours"):
            solfeda_counts[side] = {p: r["sites"] for p, r in pair[side].pin_access()["pins"].items()
                                    if r["mode"] == "via"}
            mine = {p: n for p, (layer, n, _) in acc[side].items() if layer == "li1"}
            if solfeda_counts[side] != mine:
                print("note: %s %s: LEF count %s, SolfEDA (layout) %s" % (cell, side, mine, solfeda_counts[side]))
        widest = max(c.boundary.x1 - c.boundary.x0 for c in pair.values()) + 2 * CROP_NM
        tallest = max(c.boundary.y1 - c.boundary.y0 for c in pair.values()) + 2 * CROP_NM
        stacked, scale = pair_layout(widest, tallest)
        ims = {}
        for side, c in pair.items():
            mk = markers(acc[side])
            ims[side] = thumbnail(c, scale, mk)
            c.render(out / "layout/full" / ("%s_%s.svg" % (cell, side)), scale=FULL_SCALE, layers=LAYERS,
                     annotate=True, markers=mk, grid_nm=500)
        pair_picture(ims["stock"], ims["ours"], out / "layout" / ("%s_pair.png" % cell), stacked)
        if cell in NEW:              # the new cell alone, as wide as the picture allows
            c = pair["ours"]
            alone = min(PAIR_W / (c.boundary.x1 - c.boundary.x0 + 2 * CROP_NM),
                        HALF_H / (c.boundary.y1 - c.boundary.y0 + 2 * CROP_NM))
            single_picture(thumbnail(c, alone, markers(acc["ours"])), out / "layout" / ("%s_new.png" % cell))
        record[cell] = {"reference": ref, **{side: {p: {"layer": layer, "points": n,
                                                       "solfeda_points": solfeda_counts[side].get(p)}
                                                   for p, (layer, n, _) in v.items()} for side, v in acc.items()}}
        print("%-9s stock %s | ours %s" % (cell, {p: v[1] for p, v in acc["stock"].items()},
                                             {p: (v[1] if v[0] == "li1" else "met1") for p, v in acc["ours"].items()}),
              flush=True)
    legend(pair["ours"], out / "layout" / "legend.png")
    path.write_text(json.dumps({k: record[k] for k in sorted(record)}, indent=1) + "\n")


if __name__ == "__main__":
    main()
