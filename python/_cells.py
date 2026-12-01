"""Shared command line and checks of the cell generators in this folder (sky130_faster B2.3).

Every `<cell>.py` here defines `build(name=..., **options)`, which returns a SolfEDA `CellIR`, and the
options `RELEASED` that give the cell in the release. It ends with `main(build, "<cell>", RELEASED)`:

    python python/<cell>.py --out DIR                 DIR/sky130_fd_sc_hs__<cell>.gds and .cdl
    python python/<cell>.py --out DIR --compare REF   compare the GDS with REF (a GDS file, or a library
                                                      folder whose gds/cells/ holds the cell); exit 1 if not equal
    python python/<cell>.py --out DIR --check         also run SolfEDA's own DRC / LVS check on the cell

The comparison (`compare_gds`) is geometric: a boolean XOR of every (layer, datatype) must be empty, and the
labels (text, layer, texttype, position), the bounding box and the top-cell name must match. Byte equality is
not required (structure order and timestamps differ between writers).
"""
import argparse
import sys
from pathlib import Path

PREFIX = "sky130_fd_sc_hs__"
SOLFEDA_COMMIT = "9c13cc429d54aa96e0387fa8f001ecda75b37b70"   # the SolfEDA these scripts were verified with
SOLFEDA_VERSION = "0.2.0"


def compare_gds(a, b):
    """Geometric comparison of two single-top GDS files. Returns a dict; `equal` is the verdict."""
    import klayout.db as db

    def load(path):
        layout = db.Layout()
        layout.read(str(path))
        tops = layout.top_cells()
        if len(tops) != 1:
            raise ValueError("%s: expected one top cell, found %s" % (path, [t.name for t in tops]))
        return layout, tops[0]

    la, ca = load(a)
    lb, cb = load(b)
    keys = set()
    for layout in (la, lb):
        for index in layout.layer_indexes():
            info = layout.get_info(index)
            keys.add((info.layer, info.datatype))
    xor = {}
    for layer, datatype in sorted(keys):
        regions = []
        for layout, cell in ((la, ca), (lb, cb)):
            index = layout.find_layer(layer, datatype)
            regions.append(db.Region() if index is None else db.Region(cell.begin_shapes_rec(index)))
        diff = regions[0] ^ regions[1]
        if not diff.is_empty():
            xor["%d/%d" % (layer, datatype)] = round(diff.area() * la.dbu * la.dbu, 6)

    def labels(layout, cell):
        out = []
        for index in layout.layer_indexes():
            info = layout.get_info(index)
            for shape in cell.shapes(index).each(db.Shapes.STexts):
                text = shape.text
                out.append((text.string, info.layer, info.datatype, text.x, text.y))
        return sorted(out)

    labels_a, labels_b = labels(la, ca), labels(lb, cb)
    result = {
        "xor_um2": xor,
        "layers": len(keys),
        "labels": len(labels_a),
        "labels_equal": labels_a == labels_b,
        "bbox": (str(ca.dbbox()), str(cb.dbbox())),
        "name": (ca.name, cb.name),
    }
    result["equal"] = (not xor and result["labels_equal"] and result["bbox"][0] == result["bbox"][1]
                       and ca.name == cb.name)
    return result


def write(cell, out):
    """Write the cell's GDS (top = the cell name) and its CDL subcircuit into `out`."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    gds, cdl = out / (cell.name + ".gds"), out / (cell.name + ".cdl")
    cell.write_gds(str(gds))
    cdl.write_text("*.SCALE MICRON\n" + cell.cdl.strip() + "\n")
    return gds, cdl


def main(build, cell, released=None, argv=None):
    ap = argparse.ArgumentParser(description="Generate sky130_fd_sc_hs__%s (sky130_faster B2.3) with SolfEDA." % cell)
    ap.add_argument("--out", required=True, help="output folder")
    ap.add_argument("--compare", metavar="REF", help="a GDS file, or a library folder (its gds/cells/, or tech/gds/ of a kit release)")
    ap.add_argument("--check", action="store_true", help="run SolfEDA's DRC / LVS check on the cell")
    a = ap.parse_args(argv)
    import solfeda

    if getattr(solfeda, "__version__", None) != SOLFEDA_VERSION:
        print("note: SolfEDA %s is installed; these scripts were verified with %s (commit %s)" % (
            getattr(solfeda, "__version__", "?"), SOLFEDA_VERSION, SOLFEDA_COMMIT[:12]))
    built = build(name=PREFIX + cell, **(released or {}))
    gds, cdl = write(built, a.out)
    print("wrote %s and %s" % (gds, cdl))
    status = 0
    if a.check:
        from solfeda.ir.checks import describe

        print(describe(built.check()))
    if a.compare:
        ref = Path(a.compare)
        if ref.is_dir():
            sub = ref / "gds" / "cells"
            ref = (sub if sub.is_dir() else ref / "tech" / "gds") / (PREFIX + cell + ".gds")
        r = compare_gds(gds, ref)
        print("%s against %s: %s (%d layers, %d labels; XOR %s; labels %s; bbox %s)" % (
            cell, ref, "EQUAL" if r["equal"] else "DIFFERENT", r["layers"], r["labels"], r["xor_um2"] or "empty",
            "equal" if r["labels_equal"] else "differ", "equal" if r["bbox"][0] == r["bbox"][1] else r["bbox"]))
        status = 0 if r["equal"] else 1
    sys.exit(status)
