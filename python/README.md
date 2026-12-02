# Cell generators (SolfEDA)

One Python script per custom cell of sky130_faster B2.5. Each script draws its cell with
[SolfEDA](#install-solfeda)'s cell IR and writes the cell's GDS and CDL. The output is the release's cell:
every script is checked to give the same geometry as `gds/cells/sky130_fd_sc_hs__<cell>.gds` and the same
transistors as the cell's subcircuit in `cdl/sky130_fd_sc_hs.cdl`.

| Cells | How they are drawn |
|---|---|
| inv_2, inv_4, nand2_1, nand2_2, nand3_2, nand4_2, and2_2, and2_4, xor2_2, xor2_4, dfxtp_2, dfxtp_4 | from scratch (hand-drawn generators); and2_2 is re-drawn for pin access in B2.3, and2_4, nand2_2, nand4_2, xor2_4, dfxtp_2 and dfxtp_4 in B2.4 (`pin_access=True`, the default; `pin_access=False` gives the B2.3 cell); all except inv_4 re-drawn with simpler layouts in B2.5 (the default; `build(**B24)` gives the B2.4 cell) |
| nand2_8 | from scratch, on 15 sites instead of 17; flush contact pads in B2.5 (`build(**{**RELEASED, **B24})` gives the B2.4 cell) |
| nand2_12, nand2_16 | from scratch; new cells with no SkyWater counterpart; flush contact pads in B2.5 (`build(**{**RELEASED, **B24})` gives the B2.4 cell) |
| xor2_1, xnor2_1, xnor2_2, mux2_1, mux2_2, mux2i_1, a21oi_1/2, a22oi_1/2, a222oi_1/2, o21ai_1/2, o22ai_1/2 | SkyWater's layout from SolfEDA's bundled copy of the stock cells (`CellIR.from_library`), with transistor widths changed |
| mux2i_2, mux2i_4, mux4_2 | from scratch; transmission-gate multiplexers with gate-only inputs; mux4_2 re-drawn for pin access in B2.4; S (mux2i) and A0, A2, S0 (mux4_2) put on the routing grid in B2.5 (`build(**B24)` gives the B2.4 cell) |

Each script's docstring says what the cell is, what changed against SkyWater's cell, and lists its devices
with their sizes. `build(name=..., **options)` returns the SolfEDA `CellIR`; `RELEASED` holds the options
that give the released cell (empty where the defaults are the released cell).

Shared code:

| Module | What |
|---|---|
| `_cells.py` | the command line every script ends with, the GDS / CDL writer and the geometric comparison |
| `_retune.py` | edits of a stock cell's SolfEDA drawing (the sixteen resized cells) |
| `_dfxtp.py` | the flip-flop drawing (dfxtp_2, dfxtp_4) |
| `_nand2_wide.py` | the wide NAND2 drawing (nand2_12, nand2_16) |
| `_ptl.py`, `_mux2i.py` | drawing helpers of the transmission-gate cells; the MUX2I drawing (mux2i_2, mux2i_4) |

## Install SolfEDA

The scripts need SolfEDA **at commit `9c13cc429d54aa96e0387fa8f001ecda75b37b70`** (version 0.2.0,
2026-11-29), with Python 3.10 or newer. SolfEDA is not published on PyPI; install it from a checkout at that
commit into a virtual environment:

```sh
python3 -m venv .venv && . .venv/bin/activate
git -C SOLFEDA_CHECKOUT checkout 9c13cc429d54aa96e0387fa8f001ecda75b37b70
python -m pip install -e SOLFEDA_CHECKOUT              # brings klayout, gdstk, numpy, scipy, ...
```

`requirements.txt` records the same commit and SolfEDA's own dependencies. No Cadence kit and no SKY130 PDK are
needed: the resized cells start from SolfEDA's bundled copy of SkyWater's sky130_fd_sc_hs layouts. Verified with
Python 3.10.12, klayout 0.30.6, gdstk 1.0.2 and numpy 2.2.6.

## Run

One cell (from the repository root):

```sh
python python/nand2_8.py --out out                     # out/sky130_fd_sc_hs__nand2_8.gds and .cdl
python python/nand2_8.py --out out --compare .         # and compare with gds/cells/
python python/nand2_8.py --out out --check             # and run SolfEDA's DRC / LVS check
```

Every cell, compared with the release (GDS geometry and CDL transistors), as a table:

```sh
python tests/check_generators.py [--drc] [--out out]
```

## Pictures and pin access for the README

`render_cells.py` draws the README's layout pictures (one stitched `<cell>_pair.png` per cell, stock and ours at one scale, and a shared `legend.png`; full-size SVGs in `layout/full/`) with SolfEDA's cell IR: stock from
`CellIR.from_library` (SolfEDA's bundled copy of SkyWater's layouts; nand2_12 and nand2_16 beside stock nand2_8),
ours from the generators here, both with the same layers, scale and annotation. It outlines in magenta where a
router can land a contact on each li1 signal pin and writes the pin-access counts
(`docs/figures/pin_access.json`: `python/pinaccess.py`, from the base kit, on the stock and the release
LEF, with SolfEDA's own count from the layout beside it). It needs Pillow and the stock kit's release folder for
the stock LEF:

```sh
python python/render_cells.py --stock STOCK_RELEASE          # -> docs/figures/layout/, pin_access.json
python3 docs/figures/make_cell_figures.py --stock STOCK_RELEASE   # schematics, delays, input caps
python3 docs/figures/make_cell_figures.py --readme-table          # the README table and Cell layouts section
```

SolfEDA has no schematic renderer; the schematics are drawn with matplotlib by `make_cell_figures.py`.

## How the comparison is done

`_cells.compare_gds` reads both GDS files with KLayout and requires, for every (layer, datatype) of either file,
an empty boolean XOR; equal labels (text, layer, texttype and position); the same bounding box; and the same
top-cell name. `tests/check_generators.py` also compares the generated CDL with the release CDL: the same ports
in the same order and the same transistors (nets, model, W and L).

Result with SolfEDA `9c13cc4`: all 34 cells equal in GDS geometry and in CDL, and all 34 GDS files are also
byte-identical to the release's (the seven cells re-drawn in B2.4 and the seventeen re-drawn in B2.5 were written
by these scripts; for each of the seventeen, its B2.4 options give the B2.4 cell, geometrically equal). SolfEDA's own
check reports every cell clean (DRC and LVS). Its pin-access report flags no pin: since B2.4 every signal pin on
li1 has at least 126 via landing sites (mux2i_2 Y); B2.3 had six pins under SolfEDA's advisory floor of 32
(and2_4 A, the flip-flops' CLK and D, mux4_2 S0, nand4_2 D).

## In CI

`tests/run_ci_checks.sh generators` runs `tests/check_generators.py`. When `solfeda` cannot be imported it prints
`generators: SKIPPED, SolfEDA is not installed` and passes. **On GitHub Actions this step is skipped**, because
SolfEDA is not installable there (no public package or repository). Run it locally after installing SolfEDA;
`REQUIRE_SOLFEDA=1` turns the skip into a failure.

## Not in SolfEDA (candidates for upstreaming)

These scripts use SolfEDA's public API (`CellBuilder`, `CellIR`, `Mos`, `solfeda.process.sky130.columns`)
unchanged. These helpers of their own could move into SolfEDA:

- `_cells.compare_gds`: geometric equality of two GDS cells (XOR per layer, labels, bounding box). SolfEDA's
  `CellIR.difference` compares two IR objects, not a GDS file against an IR.
- `_retune.retune`: editing a library cell through its `to_python()` text (resize transistors, drop the contacts
  a narrower channel leaves stranded). A structured edit API on `CellIR` would replace the regular expressions.
- `_ptl.Row`: a row builder for pass-transistor cells (one diffusion rectangle per channel, contact strips,
  poly contacts with their npc).
- Writing a cell's GDS and its CDL without the publication checks of `CellIR.write` (`_cells.write`).
- Pin access of a pin drawn on met1: SolfEDA reports it as `direct` with no count. A count of via1 landings would
  need the router's patch rules (the via1 landing is wider than these 0.23 um met1 pins), so the README table
  shows such pins as "met1".

## Open Liberty

The open Liberty in [`lib/open/`](../lib/open/README.md) comes from SolfEDA's `solfeda.libchar` package (extraction,
ngspice characterization and the Liberty writer). That package is on SolfEDA's `open-liberty` branch (based on commit
`2878629`), not at the commit pinned above. [lib/open/README.md](../lib/open/README.md#how-it-was-made-solfeda) has
the commands and the method.

## License

The scripts are this project's own work, MIT-licensed (`LICENSE`); `NOTICE.md` says so. The
GDS they produce for the resized cells is SkyWater's layout with changed transistors, which stays under
Apache-2.0 like the rest of SkyWater's cells.
