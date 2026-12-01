"""Drawing helpers shared by the pass-transistor cells. All coordinates are integer nm.

`Row` wraps a CellBuilder with the few shapes these cells are made of: diffusion islands made
of one rectangle per channel (so a taller channel always carries its own 250 nm of diffusion to
each side), licon strips under li1, poly contacts with their npc, mcon landings and the implants.

Used by _mux2i.py and mux4_2.py (sky130_faster B2.4).
"""
from solfeda import CellBuilder
from solfeda import Mos

NMOS, PMOS = "nfet_01v8_lvt", "pfet_01v8"
PT = 3095            # top of the p channels
PB = 1840            # lowest p channel bottom
NB = 370             # lowest n channel bottom, as in the stock cells (lvtn from 190: lvtn.2 across a flipped row);
                     # the first licon is centred at NB + 145 = 515, with 60 nm of active under it (licon.5c)
L = 150
ROW = 3330


class Row:
    def __init__(self, name, width, ports):
        self.b = CellBuilder(name, width_nm=width, ports=ports)
        self.b.frame(implants=False)
        self.width = width
        self.npc = []
        self.count = {"n": 0, "p": 0}

    # ---- transistors ---------------------------------------------------------------------
    def island(self, row, gates, *, left, right):
        """One diffusion island. `gates` is [(x, y0, y1, (left net, gate net, right net)), ...] with x the
        left poly edge; `left`/`right` are the island's x ends. Channels of different height
        are joined by the height they share; the taller keeps its height 250 nm to each side,
        or to 75 nm from the next gate when that is closer."""
        b = self.b
        gates = sorted(gates)
        for i, (x, y0, y1, nets) in enumerate(gates):
            a, c = left, right
            if i:
                px, py0, py1, _ = gates[i - 1]
                a = px + L if (py0 <= y0 and py1 >= y1) else px + L + 75
                if x - a < 250:
                    raise ValueError(f"channel at x={x} has {x - a} nm of its own diffusion to the left")
            if i < len(gates) - 1:
                nx, ny0, ny1, _ = gates[i + 1]
                c = nx if (ny0 <= y0 and ny1 >= y1) else nx - 75
                if c - x - L < 250:
                    raise ValueError(f"channel at x={x} has {c - x - L} nm of its own diffusion to the right")
            b.rect("diff", a, y0, c, y1)
            k = self.count[row]
            self.count[row] += 1
            model, body = (NMOS, "VNB") if row == "n" else (PMOS, "VPB")
            b.device(Mos(f"M{row.upper()}{k}", model, nets[0], nets[1], nets[2], body, y1 - y0, L))
        b.rect("diff", left, max(g[1] for g in gates), right, min(g[2] for g in gates))

    def poly(self, x0, y0, x1, y1):
        self.b.rect("poly", x0, y0, x1, y1)

    # ---- contacts ------------------------------------------------------------------------
    def strip(self, x, ys, y0=None, y1=None):
        """Diffusion licons centred at (x, y) under a 170 nm li1 strip that passes them by 80 nm."""
        for y in ys:
            self.b.cut("licon", x, y)
        y0 = min(ys) - 165 if y0 is None else y0
        y1 = max(ys) + 165 if y1 is None else y1
        self.b.rect("li1", x - 85, y0, x + 85, y1)
        return (x - 85, y0, x + 85, y1)

    def pad(self, x, y, poly, li=None):
        """Poly contact centred at (x, y) on the poly rectangle `poly`, with li1 and npc."""
        self.b.cut("licon", x, y)
        self.b.rect("poly", *poly)
        li = li or (x - 165, y - 85, x + 165, y + 85)
        self.b.rect("li1", *li)
        self.npc.append((x - 185, y - 185, x + 185, y + 185))
        return li

    def mcon(self, x, y, along="y"):
        """mcon with a met1 landing whose 60 nm ends lie along `along`."""
        self.b.cut("mcon", x, y)
        a, c = (115, 145) if along == "y" else (145, 115)
        self.b.rect("met1", x - a, y - c, x + a, y + c)

    def li(self, x0, y0, x1, y1):
        self.b.rect("li1", x0, y0, x1, y1)

    def m1(self, x0, y0, x1, y1):
        self.b.rect("met1", x0, y0, x1, y1)

    # ---- implants ------------------------------------------------------------------------
    def implants(self, *, n_top, n_bottom=NB, notches=(), base=1710):
        """nsdm below 1660, psdm above `base` with rectangular notches [(x0, x1, y_top)] raised
        around poly contacts that sit higher than the standard contact row, lvtn around the n
        gates up to `n_top` + 180, and one npc band over the standard contact row plus the
        recorded pad squares."""
        b, w = self.b, self.width
        b.rect("nsdm", 0, -190, w, 1660)
        top = max([base] + [n[2] for n in notches])
        b.rect("psdm", 0, top, w, ROW + 190)
        edge = 0
        for x0, x1, y in sorted(notches):
            if x0 > edge:
                b.rect("psdm", edge, base, x0, top)
            if y < top:
                b.rect("psdm", x0, y, x1, top)
            edge = x1
        if edge < w and top > base:
            b.rect("psdm", edge, base, w, top)
        b.rect("lvtn", 190, n_bottom - 180, w - 190, n_top + 180)
        for box in self.npc:
            b.rect("npc", *box)

    def build(self):
        return self.b.build()


# From the pass-transistor XOR2 drawing, which the multiplexers reuse
NB1 = 615                    # n channel bottom over a poly bar under the n row
BAR = (105, 255)             # that bar (y range)
E = 40                       # active past an end contact (60 nm above and below it instead)


def ladder(y0, y1, *, first=145, pitch=340, top=3075):
    """Licon centres in a channel span: 60 nm of active under the first, strip end below `top`."""
    return [y for y in range(y0 + first, y1 - 124, pitch) if y + 165 <= top]
