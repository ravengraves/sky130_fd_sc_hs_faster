"""Minimal edits of a stock master: start from its dumped builder script and change a few lines.

    cell = retune("xor2_1", fets={"M5": dict(w=1255)}, drop_licons=[(2805, 985)], ...)

The stock masks come from `CellIR.from_library(name).to_python()` at build time: SolfEDA's bundled
copy of SkyWater's sky130_fd_sc_hs layouts, so no kit is needed. The routing, pins and every
rectangle not named in the edit stay exactly as the foundry drew them.

  stretch_p      every PMOS whose channel top is the stock 2960 nm goes to this top (3095 = full row)
  fets           {instance: {y, w, sd, poly}} replacements of fet() keywords (nm)
  drop_licons    licon centres to remove; add_licons centres to add
  drop / add     {mask: [boxes]} rectangles of the rects() lists to remove or add
  replace        [(old text, new text)] literal edits of the script for anything else

Used by the sixteen resized cells (sky130_faster B2.3).
"""
import re

from solfeda import CellIR


def stranded_licons(cell):
    """Centres of diffusion licons that the active no longer encloses by 40 nm."""
    import klayout.db as db

    masks = cell.masks()
    active = masks.get((65, 20), db.Region()) + masks.get((65, 44), db.Region())
    poly = masks.get((66, 20), db.Region())
    found = []
    for cut in masks.get((66, 44), db.Region()).each():
        box = cut.bbox()
        on_poly = (db.Region(box) - poly).is_empty()
        if not on_poly and not (db.Region(box.enlarged(40, 40)) - active.merged()).is_empty():
            found.append(((box.left + box.right) // 2, (box.bottom + box.top) // 2))
    return found


def retune(master, *, auto_drop=False, **options):
    """See the module text. `auto_drop=True` also removes licons a shrunk channel leaves stranded."""
    cell = _retune(master, **options)
    if auto_drop:
        gone = stranded_licons(cell)
        if gone:
            options["drop_licons"] = list(options.get("drop_licons", ())) + gone
            cell = _retune(master, **options)
    return cell


def variant(master, **defaults):
    """A build() for a tuned cell script: `stretch`, `keep` and one width per transistor.

    build(stretch=3095, keep="M6+M10", M4=420, M8t=870): PMOS whose top is one of the stock tops go
    to `stretch` unless named in `keep`; `M4=420` sets a width keeping the channel bottom, `M8t=870`
    keeping its top. Licons that no longer land on active are removed.
    """
    def build(name=f"sky130_fd_sc_hs__{master}", *, stretch=3095, keep="", tops="2680+2840+2960", **widths):
        options = {**defaults, **widths}
        fets = {}
        for key, value in options.items():
            if value:
                fets[key.rstrip("t")] = dict(w=int(value), keep_top=key.endswith("t"))
        return retune(master, name=name, stretch_p=stretch, keep=tuple(filter(None, keep.split("+"))),
                      stretch_tops=tuple(int(t) for t in str(tops).split("+")), fets=fets, auto_drop=True)
    return build


def _retune(master, *, name=None, stretch_p=None, stretch_tops=(2960,), keep=(), fets=None, drop_licons=(),
            add_licons=(), drop=None, add=None, replace=()):
    source = CellIR.from_library(master).to_python()
    name = name or f"sky130_fd_sc_hs__{master}"
    source = source.replace(f'name="sky130_fd_sc_hs__{master}"', f'name="{name}"')
    fets = {k: dict(v) for k, v in (fets or {}).items()}

    def edit_fet(match):
        text = match[0]
        instance = re.search(r'b\.fet\("(\w+)"', text)[1]
        keys = {k: v for k, v in re.findall(r"\b(x|y|w)=(\d+)", text)}
        change = dict(fets.pop(instance, {}))
        if (stretch_p and '"pfet_01v8"' in text and int(keys["y"]) + int(keys["w"]) in stretch_tops
                and "w" not in change and instance not in keep):
            change["w"] = stretch_p - int(keys["y"])
        if change.pop("keep_top", False):
            change["y"] = int(keys["y"]) + int(keys["w"]) - change["w"]
        if "poly" not in change and ("w" in change or "y" in change):
            # Keep the stock poly ends where they are; a channel that grows past one keeps a 130 nm endcap.
            y0, w0 = int(keys["y"]), int(keys["w"])
            y1, w1 = change.get("y", y0), change.get("w", w0)
            bottom, top = map(int, re.search(r"poly=\((\d+), (\d+)\)", text).groups())
            change["poly"] = (max(130, bottom + y1 - y0), max(130, top + (y0 + w0) - (y1 + w1)))
        for key, value in change.items():
            if key in ("sd", "poly"):
                text = re.sub(rf"\b{key}=\(\d+, \d+\)", f"{key}=({value[0]}, {value[1]})", text)
            else:
                text = re.sub(rf"\b{key}=\d+", f"{key}={value}", text)
        return text

    source = re.sub(r"b\.fet\([^)]*\)[^)]*\)[^)]*\)", edit_fet, source)
    if fets:
        raise ValueError(f"no such transistors: {sorted(fets)}")
    for x, y in drop_licons:
        new, count = re.subn(rf"\({x}, {y}\),?\s*", "", source, count=1)
        if not count:
            raise ValueError(f"no licon at ({x}, {y})")
        source = new
    scope = {}
    tail = ""
    if add_licons:
        tail += f"    b.cuts(\"licon\", {list(add_licons)!r})\n"
    for mask, boxes in (add or {}).items():
        tail += f"    b.rects({mask!r}, {list(boxes)!r})\n"
    for mask, boxes in (drop or {}).items():
        for box in boxes:
            text = "(" + ", ".join(map(str, box)) + ")"
            block = re.search(rf'b\.rects\("{mask}", \[(.*?)\]\)', source, re.S)
            if text not in block[1]:
                raise ValueError(f"no {mask} rectangle {text}")
            body = re.sub(re.escape(text) + r",?\s*", "", block[1], count=1)
            source = source[:block.start(1)] + body + source[block.end(1):]
    for old, new in replace:
        if old not in source:
            raise ValueError(f"script has no {old!r}")
        source = source.replace(old, new)
    source = source.replace("    return b.build()", tail + "    return b.build()")
    source = re.sub(r",\s*\]\)", "])", source)
    exec(compile(source, f"<retuned {master}>", "exec"), scope)
    return scope["build"]()
