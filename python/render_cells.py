#!/usr/bin/env python3
"""Layout pictures and pin-access counts of the 34 cells, stock against this library, drawn with SolfEDA.

  python python/render_cells.py --stock STOCK_RELEASE [--release RELEASE] [--out DIR] [--cells a,b,...]

For each cell it renders, with SolfEDA's `render` and the same settings for both pictures of a pair:

  stock     `CellIR.from_library(<stock cell>)`, SolfEDA's bundled copy of SkyWater's layout (nand2_12 and
            nand2_16 are compared with stock nand2_8)
  ours      the cell as this folder's generator builds it (`<cell>.py`, its RELEASED options)

into DIR (default: docs/figures):

  layout/<cell>_stock.png, layout/<cell>_ours.png       thumbnails, both at one scale, at most 640 px wide
  layout/full/<cell>_stock.svg, layout/full/<cell>_ours.svg   the same pictures in full, as SVG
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
THUMB_MAX = 640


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


def thumbnail(svg_cell, path, scale, mk):
    svg_cell.render(path, scale=scale, layers=LAYERS, annotate=True, markers=mk, grid_nm=1000, gates=False)
    from PIL import Image

    im = Image.open(path).convert("RGB")
    if im.width > THUMB_MAX:          # never expected with the scale chosen below; a safety net
        im = im.resize((THUMB_MAX, round(im.height * THUMB_MAX / im.width)), Image.LANCZOS)
    im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)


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
        widest = max(c.boundary.x1 for c in pair.values()) + 1300     # margins and the legend column
        scale = min(0.12, (THUMB_MAX - 170) / widest)
        for side, c in pair.items():
            mk = markers(acc[side])
            thumbnail(c, out / "layout" / ("%s_%s.png" % (cell, side)), scale, mk)
            c.render(out / "layout/full" / ("%s_%s.svg" % (cell, side)), scale=FULL_SCALE, layers=LAYERS,
                     annotate=True, markers=mk, grid_nm=500)
        record[cell] = {"reference": ref, **{side: {p: {"layer": layer, "points": n,
                                                       "solfeda_points": solfeda_counts[side].get(p)}
                                                   for p, (layer, n, _) in v.items()} for side, v in acc.items()}}
        print("%-9s stock %s | ours %s" % (cell, {p: v[1] for p, v in acc["stock"].items()},
                                             {p: (v[1] if v[0] == "li1" else "met1") for p, v in acc["ours"].items()}),
              flush=True)
    path.write_text(json.dumps({k: record[k] for k in sorted(record)}, indent=1) + "\n")


if __name__ == "__main__":
    main()
