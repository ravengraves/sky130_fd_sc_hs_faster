# sky130_faster: a faster sky130_fd_sc_hs standard-cell library for Cadence

**Release B2.6 (2026.12.05).** SkyWater's open 130 nm high-speed standard-cell library `sky130_fd_sc_hs` (1.8 V,
392 cells) set up for Cadence (Genus, Innovus, Pegasus, Quantus, Spectre, Virtuoso), with **32 cells replaced by
faster designs** and **two new cells** (nand2_12, nand2_16). It is a drop-in replacement: the replaced cells keep
SkyWater's names, pins, functions and footprints, so RTL and flow scripts need no change.

- **32 replaced cells:** hand-drawn layouts (inv, nand2/3/4, and2, xor2, dfxtp; nand2_8 two sites narrower than
  stock), SkyWater's circuits with resized transistors (xor2_1, xnor2, mux2, mux2i_1, a21oi, a22oi,
  a222oi, o21ai, o22ai), and transmission-gate multiplexers with buffered inputs (mux2i_2, mux2i_4, mux4_2).
- **Spectre-referenced Liberty (B2.6):** every measured value of `lib/` (timing, pin capacitance, power) is an
  absolute Spectre measurement on Quantus field-solver extractions of the cells as drawn, for the 34 cells and for
  SkyWater's own cells, with settle-window input capacitance; nothing is scaled to SkyWater's shipped tables. Those
  tables are faster than simulation of the layouts, so **the periods quoted up to B2.5 were about 30 % optimistic**
  ([what changed](docs/details.md#what-changed-in-the-timing-reference-b26)).
- **Stock cells at Spectre values** in [`lib/stock_spectre/`](lib/stock_spectre/): SkyWater's cells measured the same
  way, the reference for every comparison in this README.
- **diode_2**, SkyWater's antenna diode, has a Liberty entry.
- **Pin access (B2.4):** seven cells re-drawn so that every signal pin on li1 has at least 126 legal via positions
  (B2.3: down to 1), for routers other than Innovus; OpenROAD routes maf32 without violations.
- **Simpler layouts (B2.5):** seventeen of the hand-drawn cells re-drawn with simpler, more regular layouts (two
  contacts instead of three between gates, poly plates, plain strips, inputs on the routing grid), with the same
  transistors and footprints, 0 to 2 % faster than B2.4 at 60 ps and 5 / 20 fF (three cleanups +0.02 to +0.13 %).
- **Open Liberty** in [`lib/open/`](lib/open/README.md): the same cells characterized with open tools only (SolfEDA
  extraction and ngspice), with absolute values, for flows such as Yosys and OpenROAD. The TT, SS -40 C, SS 150 C and
  FF -40 C corners have 276 cells.

Validated with Genus 25.15, Innovus 20.16, Pegasus 25.10, Quantus 25.1, Spectre 25.1 and Virtuoso / Abstract IC25.1.
All paths inside are relative. Changes: [CHANGELOG.md](CHANGELOG.md); background, method and known limits:
[docs/details.md](docs/details.md).

## Built on

SkyWater's [`sky130_fd_sc_hs`](https://github.com/google/skywater-pdk-libs-sky130_fd_sc_hs) (Apache-2.0) and the
`sky130_fd_sc_hs` Cadence kit, release 2026.11.27 (generator `sky130cad`, MIT), which supplies the Cadence views,
decks and setup scripts of the other cells; the 34 cells were built on that base. The cells are regenerated with the
scripts in [`python/`](python/README.md) and [SolfEDA](python/README.md#install-solfeda) (pinned commit in
`python/README.md`).

## Results: a 32-bit floating-point multiply-add, stock cells against this library

`maf32`, a two-stage binary32 fused multiply-add (about 16,000 cell instances), synthesized with Genus and placed
and routed with Innovus, signed off with Pegasus DRC and full-chip LVS. **Both libraries carry Spectre values**: this
library's `lib/` against SkyWater's cells measured the same way (`lib/stock_spectre/`). Each was synthesized once at
7.0 ns with the same recipe, placed and routed at 7.0 ns, then at tighter targets until one no longer closed. "Clean"
means setup and hold slack >= 0 in every view, DRC 0 and LVS MATCH. Values are the mean of the trials with the range
in brackets.

**At the common 7.0 ns target:**

| | Stock (Spectre) | sky130_faster B2.6 |
|---|---:|---:|
| Target clock period (synthesis and place and route) | 7.0 ns | 7.0 ns |
| Trials / clean | 5 / 2 | 4 / 4 |
| **Achieved period**, best clean trial | **6.898 ns** | **6.463 ns** |
| **Achieved period**, best trial | **6.898 ns** | **6.463 ns** |
| Achieved period, mean (min to max) | 7.163 (6.898 to 7.613) ns | 6.698 (6.463 to 6.880) ns |
| Worst setup slack, SS 1.60 V -40 C | -0.163 (-0.613 to +0.102) ns | +0.302 (+0.120 to +0.537) ns |
| Worst setup slack, SS 1.60 V 150 C | +0.041 (-0.271 to +0.223) ns | +0.426 (+0.324 to +0.601) ns |
| Worst setup slack, TT 1.80 V 25 C | +2.159 (+2.016 to +2.275) ns | +2.454 (+2.404 to +2.568) ns |
| Worst hold slack, FF 1.95 V -40 C (the hold view) | +0.027 (-0.060 to +0.051) ns | +0.050 (+0.048 to +0.052) ns |
| Cell area (standard cells without fill and taps) | 191,286 (171,607 to 204,680) um2 | 208,134 (206,369 to 209,860) um2 |
| Core area | 260,794 (260,207 to 261,185) um2 | 321,726 (321,454 to 321,998) um2 |
| Cell instances (without fill and taps) | 18,039 (15,868 to 19,474) | 15,352 (15,264 to 15,426) |
| **Total power, TT, physical Liberty** | **56.2** (52.7 to 59.1) mW | **78.9** (77.8 to 79.9) mW |
| **Energy per cycle, TT, physical Liberty** | **393** (369 to 413) pJ | **552** (544 to 559) pJ |
| Pegasus DRC / full-chip LVS | all 0 / all MATCH | all 0 / all MATCH |
| Innovus verify_drc / process antenna | 2, 2, 3, 2, 2 / 0, 1, 1, 0, 0 | 2, 1, 2, 1 / 0, 0, 0, 0 |

**Minimum period:**

| | Stock (Spectre) | sky130_faster B2.6 |
|---|---:|---:|
| Target 7.0 ns: trials / clean; best achieved | 5 / 2 clean; best 6.898 ns | 4 / 4 clean; best 6.463 ns |
| Target 6.8 ns: trials / clean; best achieved | 1 / 1 clean; best 6.794 ns | 1 / 1 clean; best 6.663 ns |
| Target 6.7 ns: trials / clean; best achieved | 2 / 0 clean; best 10.008 ns | - |
| Target 6.6 ns: trials / clean; best achieved | 3 / 0 clean; best 6.603 ns | 1 / 1 clean; best 6.596 ns |
| Target 6.5 ns: trials / clean; best achieved | - | 1 / 0 clean; best 6.709 ns |
| Target 6.4 ns: trials / clean; best achieved | - | 1 / 0 clean; best 7.197 ns |
| **Tightest clean target** | **6.8 ns** | **6.6 ns** |
| **Best clean achieved period** | **6.794 ns** (`sf_STKsp26M_p68`) | **6.463 ns** (`sf_B26L_p70`) |

[![maf32: best achieved period, cell area, power and energy per cycle](docs/maf32/maf32_summary.png)](docs/maf32/maf32_summary_full.png)

At the same 7.0 ns target every trial of this library is clean and its best trial reaches 6.463 ns, 6.3 % below the
best stock trial (6.898 ns; 2 of 5 stock trials clean); the mean of the trials is 6.5 % lower. The tightest target that
closes is 6.6 ns for this library and 6.8 ns for stock. The price is cell area +8.8 %, power at TT +40 % and energy per
cycle +40 % at the same clock, from the larger, faster cells.

**These periods are 29 to 34 % longer than those quoted up to B2.5** (4.84 ns for B2.5, 5.36 ns for stock), because
B2.6 is Spectre-referenced: the earlier Liberty files carried SkyWater's shipped tables, which are faster than
simulation of the drawn layouts. On two routed B2.5 paths simulated at transistor level with Spectre, Innovus with the
B2.5 Liberty was 29 to 32 % fast, the open Liberty with settle-window pin capacitance within 1 %
([what changed](docs/details.md#what-changed-in-the-timing-reference-b26)). The earlier stock comparisons carried the
same reference on both sides, so their relative result (about 10 % faster) remains a like-for-like comparison; it was
made at each library's own target, B2.6's (3 to 6 % depending on the measure) at a common target with the same clock
schedules.

**Open Liberty:** the same routed databases re-timed with the open Liberty ([`lib/open/`](lib/open/README.md)) give
0.986 to 1.008 times the period with `lib/` (mean 0.993); the open and Spectre libraries agree within about 2 %.
Per-trial data, power by component, the flow and the earlier trials:
[docs/details.md](docs/details.md#maf32-results-in-full).

## The 34 cells

Layout pictures of every cell, stock against ours: [Cell layouts](#cell-layouts) below. Both sides of every
&Delta; are Spectre values: our cell from `lib/`, the stock cell from `lib/stock_spectre/` (Spectre on Quantus
field-solver extractions of SkyWater's layouts), with settle-window input capacitance on both sides; up to B2.5 the
stock side was SkyWater's shipped Liberty. Delay: change of the slowest arc (the cell's largest delay; flip-flops CLK
to Q) at 60 ps / 10 fF, negative is faster; the mean over all arcs is in the details. Input cap: largest per-pin
change. Against B2.5's table (stock side SkyWater's shipped Liberty) one sign changed: xnor2_2's slowest arc at TT, now
+2.4 % (B2.5 -1.8 %). Pin access: contact positions on the
weakest signal pin (higher is better; "met1": reached directly on met1). Details: [docs/cell_specs.md](docs/cell_specs.md).

| Cell | &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C) | &Delta; input cap | Pin access | Sites |
|---|---:|---:|---|---:|
| **inv_2** | &minus;6.3 / &minus;6.2 % | &minus;3.7 % (A) | A 544&rarr;Y 204 | 3&rarr;3 |
| **inv_4** | &minus;6.0 / &minus;7.4 % | &minus;7.1 % (A) | Y 4016&rarr;A 731 | 5&rarr;5 |
| **nand2_1** | &minus;5.4 / &minus;5.3 % | &minus;3.2 % (B) | A 357&rarr;342 | 3&rarr;3 |
| **nand2_2** | &minus;16.2 / &minus;16.9 % | &minus;2.2 % (A) | A 459&rarr;B 985 | 5&rarr;5 |
| **nand2_8** | &minus;38.0 / &minus;44.2 % | &minus;1.2 % (A) | B 5373&rarr;350 | 17&rarr;15 |
| **nand3_2** | &minus;18.1 / &minus;17.5 % | +19.7 % (A) | A 323&rarr;met1 | 7&rarr;7 |
| **nand4_2** | &minus;24.0 / &minus;4.3 % | +30.3 % (A) | A 459&rarr;D 232 | 10&rarr;10 |
| **and2_2** | &minus;7.4 / &minus;3.2 % | +16.3 % (A) | A 544&rarr;X 160 | 5&rarr;5 |
| **and2_4** | &minus;13.8 / &minus;17.4 % | +13.0 % (A) | A 289&rarr;B 184 | 9&rarr;9 |
| **xor2_1** | &minus;10.5 / &minus;12.7 % | +2.8 % (B) | A 1377&rarr;1377 | 8&rarr;8 |
| **xor2_2** | &minus;27.5 / &minus;31.7 % | +42.3 % (A) | A 2159&rarr;177 | 10&rarr;10 |
| **xor2_4** | &minus;27.7 / &minus;24.9 % | +18.1 % (A) | X 3088&rarr;B 436 | 18&rarr;18 |
| **xnor2_1** | &minus;7.2 / &minus;6.1 % | +3.1 % (B) | A 459&rarr;459 | 7&rarr;7 |
| **xnor2_2** | +2.4 / &minus;6.5 % | +3.7 % (B) | A 952&rarr;952 | 11&rarr;11 |
| **mux2_1** | &minus;6.7 / &minus;5.6 % | +14.8 % (S) | S 459&rarr;459 | 9&rarr;9 |
| **mux2_2** | &minus;5.2 / &minus;3.5 % | +11.0 % (S) | A0 357&rarr;357 | 11&rarr;11 |
| **mux2i_1** | &minus;9.0 / &minus;8.2 % | +2.9 % (S) | A1 357&rarr;357 | 8&rarr;8 |
| **mux2i_2** | &minus;42.6 / &minus;40.4 % | +16.5 % (S) | A0 1533&rarr;Y 126 | 13&rarr;13 |
| **mux2i_4** | &minus;43.9 / &minus;42.1 % | +24.3 % (S) | A0 1995&rarr;Y 178 | 21&rarr;21 |
| **mux4_2** | &minus;17.6 / &minus;28.9 % | +7.2 % (A3) | A1 306&rarr;X 369 | 22&rarr;22 |
| **a21oi_1** | &minus;8.2 / &minus;7.6 % | +4.2 % (B1) | B1 180&rarr;180 | 4&rarr;4 |
| **a21oi_2** | &minus;7.5 / &minus;7.4 % | +5.4 % (B1) | B1 306&rarr;306 | 8&rarr;8 |
| **a22oi_1** | &minus;8.5 / &minus;8.0 % | +5.0 % (B2) | A1 459&rarr;459 | 6&rarr;6 |
| **a22oi_2** | &minus;7.5 / &minus;7.3 % | +5.0 % (B2) | B2 323&rarr;323 | 10&rarr;10 |
| **a222oi_1** | &minus;12.2 / &minus;11.8 % | +5.1 % (C2) | A2 748&rarr;748 | 9&rarr;9 |
| **a222oi_2** | &minus;11.4 / &minus;11.8 % | +5.4 % (C1) | A2 289&rarr;289 | 14&rarr;14 |
| **o21ai_1** | &minus;7.2 / &minus;6.0 % | +4.8 % (A2) | A2 459&rarr;459 | 5&rarr;5 |
| **o21ai_2** | &minus;6.9 / &minus;6.2 % | +5.3 % (A2) | B1 357&rarr;357 | 7&rarr;7 |
| **o22ai_1** | &minus;7.8 / &minus;6.5 % | +5.1 % (A2) | B1 357&rarr;357 | 6&rarr;6 |
| **o22ai_2** | &minus;7.0 / &minus;6.2 % | +5.0 % (A2) | B2 459&rarr;459 | 10&rarr;10 |
| **dfxtp_2** | &minus;8.3 / &minus;9.5 % | +58.7 % (D) | CLK 704&rarr;Q 247 | 18&rarr;18 |
| **dfxtp_4** | &minus;12.3 / &minus;13.5 % | +50.7 % (D) | CLK 704&rarr;442 | 20&rarr;20 |
| **nand2_12** (vs nand2_8) | &minus;40.6 / &minus;46.9 % | +48.1 % (A) | B 5373&rarr;met1 | 17&rarr;21 |
| **nand2_16** (vs nand2_8) | &minus;42.4 / &minus;48.7 % | +107.2 % (A) | B 5373&rarr;met1 | 17&rarr;29 |

Pin access: since B2.4 every signal pin on li1 has at least 126 contact positions. B2.4 re-drew the seven cells
that had a pin below 100 (and2_4, dfxtp_2, dfxtp_4, mux4_2, nand2_2, nand4_2, xor2_4; B2.3 had 1 to 92 positions on
those pins), with the same transistors and pins; nand4_2 is also back on SkyWater's 10 sites, where its slowest arc
is faster than SkyWater's at every corner ([CHANGELOG.md](CHANGELOG.md), [docs/release_notes.md](docs/release_notes.md)).

Some arcs of the replaced cells are slower than stock even where the slowest arc is faster, for example the
data-to-output fall arcs of mux2i_2 and mux2i_4 and the fall arcs of nand2_8 and inv_4 ([docs/release_notes.md](docs/release_notes.md)).
The Liberty files carry every arc.

## Cell layouts

SkyWater's cell (Original) and ours (New) at one scale, drawn by SolfEDA (`python/render_cells.py`). Magenta:
where a router can land a contact on each li1 signal pin, with the count. Click a picture for the full-size
SVG of our cell; both SVGs are linked under it. &Delta; delay and &Delta; input cap: our cell (`lib/`) against
the stock cell at Spectre values (`lib/stock_spectre/`), both Spectre on Quantus extractions with
settle-window input capacitance; 60 ps / 10 fF, negative is faster.

<img src="docs/figures/layout/legend.png" width="100%" alt="layer colours">

### inv_2:

[<img src="docs/figures/layout/inv_2_pair.png" width="100%" alt="inv_2: stock and new layout">](docs/figures/layout/full/inv_2_ours.svg)
Full size: [stock](docs/figures/layout/full/inv_2_stock.svg), [new](docs/figures/layout/full/inv_2_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;6.3 / &minus;6.2 %
- &Delta; input cap: &minus;3.7 % (A)
- Pin access: A 544&rarr;Y 204 (weakest pin)
- Sites: 3&rarr;3

### inv_4:

[<img src="docs/figures/layout/inv_4_pair.png" width="100%" alt="inv_4: stock and new layout">](docs/figures/layout/full/inv_4_ours.svg)
Full size: [stock](docs/figures/layout/full/inv_4_stock.svg), [new](docs/figures/layout/full/inv_4_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;6.0 / &minus;7.4 %
- &Delta; input cap: &minus;7.1 % (A)
- Pin access: Y 4016&rarr;A 731 (weakest pin)
- Sites: 5&rarr;5

### nand2_1:

[<img src="docs/figures/layout/nand2_1_pair.png" width="100%" alt="nand2_1: stock and new layout">](docs/figures/layout/full/nand2_1_ours.svg)
Full size: [stock](docs/figures/layout/full/nand2_1_stock.svg), [new](docs/figures/layout/full/nand2_1_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;5.4 / &minus;5.3 %
- &Delta; input cap: &minus;3.2 % (B)
- Pin access: A 357&rarr;342 (weakest pin)
- Sites: 3&rarr;3

### nand2_2:

[<img src="docs/figures/layout/nand2_2_pair.png" width="100%" alt="nand2_2: stock and new layout">](docs/figures/layout/full/nand2_2_ours.svg)
Full size: [stock](docs/figures/layout/full/nand2_2_stock.svg), [new](docs/figures/layout/full/nand2_2_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;16.2 / &minus;16.9 %
- &Delta; input cap: &minus;2.2 % (A)
- Pin access: A 459&rarr;B 985 (weakest pin)
- Sites: 5&rarr;5

### nand2_8:

[<img src="docs/figures/layout/nand2_8_pair.png" width="100%" alt="nand2_8: stock and new layout">](docs/figures/layout/full/nand2_8_ours.svg)
Full size: [stock](docs/figures/layout/full/nand2_8_stock.svg), [new](docs/figures/layout/full/nand2_8_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;38.0 / &minus;44.2 %
- &Delta; input cap: &minus;1.2 % (A)
- Pin access: B 5373&rarr;350 (weakest pin)
- Sites: 17&rarr;15

### nand3_2:

[<img src="docs/figures/layout/nand3_2_pair.png" width="100%" alt="nand3_2: stock and new layout">](docs/figures/layout/full/nand3_2_ours.svg)
Full size: [stock](docs/figures/layout/full/nand3_2_stock.svg), [new](docs/figures/layout/full/nand3_2_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;18.1 / &minus;17.5 %
- &Delta; input cap: +19.7 % (A)
- Pin access: A 323&rarr;met1 (weakest pin)
- Sites: 7&rarr;7

### nand4_2:

[<img src="docs/figures/layout/nand4_2_pair.png" width="100%" alt="nand4_2: stock and new layout">](docs/figures/layout/full/nand4_2_ours.svg)
Full size: [stock](docs/figures/layout/full/nand4_2_stock.svg), [new](docs/figures/layout/full/nand4_2_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;24.0 / &minus;4.3 %
- &Delta; input cap: +30.3 % (A)
- Pin access: A 459&rarr;D 232 (weakest pin)
- Sites: 10&rarr;10

### and2_2:

[<img src="docs/figures/layout/and2_2_pair.png" width="100%" alt="and2_2: stock and new layout">](docs/figures/layout/full/and2_2_ours.svg)
Full size: [stock](docs/figures/layout/full/and2_2_stock.svg), [new](docs/figures/layout/full/and2_2_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;7.4 / &minus;3.2 %
- &Delta; input cap: +16.3 % (A)
- Pin access: A 544&rarr;X 160 (weakest pin)
- Sites: 5&rarr;5

### and2_4:

[<img src="docs/figures/layout/and2_4_pair.png" width="100%" alt="and2_4: stock and new layout">](docs/figures/layout/full/and2_4_ours.svg)
Full size: [stock](docs/figures/layout/full/and2_4_stock.svg), [new](docs/figures/layout/full/and2_4_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;13.8 / &minus;17.4 %
- &Delta; input cap: +13.0 % (A)
- Pin access: A 289&rarr;B 184 (weakest pin)
- Sites: 9&rarr;9

### xor2_1:

[<img src="docs/figures/layout/xor2_1_pair.png" width="100%" alt="xor2_1: stock and new layout">](docs/figures/layout/full/xor2_1_ours.svg)
Full size: [stock](docs/figures/layout/full/xor2_1_stock.svg), [new](docs/figures/layout/full/xor2_1_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;10.5 / &minus;12.7 %
- &Delta; input cap: +2.8 % (B)
- Pin access: A 1377&rarr;1377 (weakest pin)
- Sites: 8&rarr;8

### xor2_2:

[<img src="docs/figures/layout/xor2_2_pair.png" width="100%" alt="xor2_2: stock and new layout">](docs/figures/layout/full/xor2_2_ours.svg)
Full size: [stock](docs/figures/layout/full/xor2_2_stock.svg), [new](docs/figures/layout/full/xor2_2_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;27.5 / &minus;31.7 %
- &Delta; input cap: +42.3 % (A)
- Pin access: A 2159&rarr;177 (weakest pin)
- Sites: 10&rarr;10

### xor2_4:

[<img src="docs/figures/layout/xor2_4_pair.png" width="100%" alt="xor2_4: stock and new layout">](docs/figures/layout/full/xor2_4_ours.svg)
Full size: [stock](docs/figures/layout/full/xor2_4_stock.svg), [new](docs/figures/layout/full/xor2_4_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;27.7 / &minus;24.9 %
- &Delta; input cap: +18.1 % (A)
- Pin access: X 3088&rarr;B 436 (weakest pin)
- Sites: 18&rarr;18

### xnor2_1:

[<img src="docs/figures/layout/xnor2_1_pair.png" width="100%" alt="xnor2_1: stock and new layout">](docs/figures/layout/full/xnor2_1_ours.svg)
Full size: [stock](docs/figures/layout/full/xnor2_1_stock.svg), [new](docs/figures/layout/full/xnor2_1_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;7.2 / &minus;6.1 %
- &Delta; input cap: +3.1 % (B)
- Pin access: A 459&rarr;459 (weakest pin)
- Sites: 7&rarr;7

### xnor2_2:

[<img src="docs/figures/layout/xnor2_2_pair.png" width="100%" alt="xnor2_2: stock and new layout">](docs/figures/layout/full/xnor2_2_ours.svg)
Full size: [stock](docs/figures/layout/full/xnor2_2_stock.svg), [new](docs/figures/layout/full/xnor2_2_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): +2.4 / &minus;6.5 %
- &Delta; input cap: +3.7 % (B)
- Pin access: A 952&rarr;952 (weakest pin)
- Sites: 11&rarr;11

### mux2_1:

[<img src="docs/figures/layout/mux2_1_pair.png" width="100%" alt="mux2_1: stock and new layout">](docs/figures/layout/full/mux2_1_ours.svg)
Full size: [stock](docs/figures/layout/full/mux2_1_stock.svg), [new](docs/figures/layout/full/mux2_1_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;6.7 / &minus;5.6 %
- &Delta; input cap: +14.8 % (S)
- Pin access: S 459&rarr;459 (weakest pin)
- Sites: 9&rarr;9

### mux2_2:

[<img src="docs/figures/layout/mux2_2_pair.png" width="100%" alt="mux2_2: stock and new layout">](docs/figures/layout/full/mux2_2_ours.svg)
Full size: [stock](docs/figures/layout/full/mux2_2_stock.svg), [new](docs/figures/layout/full/mux2_2_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;5.2 / &minus;3.5 %
- &Delta; input cap: +11.0 % (S)
- Pin access: A0 357&rarr;357 (weakest pin)
- Sites: 11&rarr;11

### mux2i_1:

[<img src="docs/figures/layout/mux2i_1_pair.png" width="100%" alt="mux2i_1: stock and new layout">](docs/figures/layout/full/mux2i_1_ours.svg)
Full size: [stock](docs/figures/layout/full/mux2i_1_stock.svg), [new](docs/figures/layout/full/mux2i_1_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;9.0 / &minus;8.2 %
- &Delta; input cap: +2.9 % (S)
- Pin access: A1 357&rarr;357 (weakest pin)
- Sites: 8&rarr;8

### mux2i_2:

[<img src="docs/figures/layout/mux2i_2_pair.png" width="100%" alt="mux2i_2: stock and new layout">](docs/figures/layout/full/mux2i_2_ours.svg)
Full size: [stock](docs/figures/layout/full/mux2i_2_stock.svg), [new](docs/figures/layout/full/mux2i_2_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;42.6 / &minus;40.4 %
- &Delta; input cap: +16.5 % (S)
- Pin access: A0 1533&rarr;Y 126 (weakest pin)
- Sites: 13&rarr;13

### mux2i_4:

[<img src="docs/figures/layout/mux2i_4_pair.png" width="100%" alt="mux2i_4: stock and new layout">](docs/figures/layout/full/mux2i_4_ours.svg)
Full size: [stock](docs/figures/layout/full/mux2i_4_stock.svg), [new](docs/figures/layout/full/mux2i_4_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;43.9 / &minus;42.1 %
- &Delta; input cap: +24.3 % (S)
- Pin access: A0 1995&rarr;Y 178 (weakest pin)
- Sites: 21&rarr;21

### mux4_2:

[<img src="docs/figures/layout/mux4_2_pair.png" width="100%" alt="mux4_2: stock and new layout">](docs/figures/layout/full/mux4_2_ours.svg)
Full size: [stock](docs/figures/layout/full/mux4_2_stock.svg), [new](docs/figures/layout/full/mux4_2_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;17.6 / &minus;28.9 %
- &Delta; input cap: +7.2 % (A3)
- Pin access: A1 306&rarr;X 369 (weakest pin)
- Sites: 22&rarr;22

### a21oi_1:

[<img src="docs/figures/layout/a21oi_1_pair.png" width="100%" alt="a21oi_1: stock and new layout">](docs/figures/layout/full/a21oi_1_ours.svg)
Full size: [stock](docs/figures/layout/full/a21oi_1_stock.svg), [new](docs/figures/layout/full/a21oi_1_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;8.2 / &minus;7.6 %
- &Delta; input cap: +4.2 % (B1)
- Pin access: B1 180&rarr;180 (weakest pin)
- Sites: 4&rarr;4

### a21oi_2:

[<img src="docs/figures/layout/a21oi_2_pair.png" width="100%" alt="a21oi_2: stock and new layout">](docs/figures/layout/full/a21oi_2_ours.svg)
Full size: [stock](docs/figures/layout/full/a21oi_2_stock.svg), [new](docs/figures/layout/full/a21oi_2_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;7.5 / &minus;7.4 %
- &Delta; input cap: +5.4 % (B1)
- Pin access: B1 306&rarr;306 (weakest pin)
- Sites: 8&rarr;8

### a22oi_1:

[<img src="docs/figures/layout/a22oi_1_pair.png" width="100%" alt="a22oi_1: stock and new layout">](docs/figures/layout/full/a22oi_1_ours.svg)
Full size: [stock](docs/figures/layout/full/a22oi_1_stock.svg), [new](docs/figures/layout/full/a22oi_1_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;8.5 / &minus;8.0 %
- &Delta; input cap: +5.0 % (B2)
- Pin access: A1 459&rarr;459 (weakest pin)
- Sites: 6&rarr;6

### a22oi_2:

[<img src="docs/figures/layout/a22oi_2_pair.png" width="100%" alt="a22oi_2: stock and new layout">](docs/figures/layout/full/a22oi_2_ours.svg)
Full size: [stock](docs/figures/layout/full/a22oi_2_stock.svg), [new](docs/figures/layout/full/a22oi_2_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;7.5 / &minus;7.3 %
- &Delta; input cap: +5.0 % (B2)
- Pin access: B2 323&rarr;323 (weakest pin)
- Sites: 10&rarr;10

### a222oi_1:

[<img src="docs/figures/layout/a222oi_1_pair.png" width="100%" alt="a222oi_1: stock and new layout">](docs/figures/layout/full/a222oi_1_ours.svg)
Full size: [stock](docs/figures/layout/full/a222oi_1_stock.svg), [new](docs/figures/layout/full/a222oi_1_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;12.2 / &minus;11.8 %
- &Delta; input cap: +5.1 % (C2)
- Pin access: A2 748&rarr;748 (weakest pin)
- Sites: 9&rarr;9

### a222oi_2:

[<img src="docs/figures/layout/a222oi_2_pair.png" width="100%" alt="a222oi_2: stock and new layout">](docs/figures/layout/full/a222oi_2_ours.svg)
Full size: [stock](docs/figures/layout/full/a222oi_2_stock.svg), [new](docs/figures/layout/full/a222oi_2_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;11.4 / &minus;11.8 %
- &Delta; input cap: +5.4 % (C1)
- Pin access: A2 289&rarr;289 (weakest pin)
- Sites: 14&rarr;14

### o21ai_1:

[<img src="docs/figures/layout/o21ai_1_pair.png" width="100%" alt="o21ai_1: stock and new layout">](docs/figures/layout/full/o21ai_1_ours.svg)
Full size: [stock](docs/figures/layout/full/o21ai_1_stock.svg), [new](docs/figures/layout/full/o21ai_1_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;7.2 / &minus;6.0 %
- &Delta; input cap: +4.8 % (A2)
- Pin access: A2 459&rarr;459 (weakest pin)
- Sites: 5&rarr;5

### o21ai_2:

[<img src="docs/figures/layout/o21ai_2_pair.png" width="100%" alt="o21ai_2: stock and new layout">](docs/figures/layout/full/o21ai_2_ours.svg)
Full size: [stock](docs/figures/layout/full/o21ai_2_stock.svg), [new](docs/figures/layout/full/o21ai_2_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;6.9 / &minus;6.2 %
- &Delta; input cap: +5.3 % (A2)
- Pin access: B1 357&rarr;357 (weakest pin)
- Sites: 7&rarr;7

### o22ai_1:

[<img src="docs/figures/layout/o22ai_1_pair.png" width="100%" alt="o22ai_1: stock and new layout">](docs/figures/layout/full/o22ai_1_ours.svg)
Full size: [stock](docs/figures/layout/full/o22ai_1_stock.svg), [new](docs/figures/layout/full/o22ai_1_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;7.8 / &minus;6.5 %
- &Delta; input cap: +5.1 % (A2)
- Pin access: B1 357&rarr;357 (weakest pin)
- Sites: 6&rarr;6

### o22ai_2:

[<img src="docs/figures/layout/o22ai_2_pair.png" width="100%" alt="o22ai_2: stock and new layout">](docs/figures/layout/full/o22ai_2_ours.svg)
Full size: [stock](docs/figures/layout/full/o22ai_2_stock.svg), [new](docs/figures/layout/full/o22ai_2_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;7.0 / &minus;6.2 %
- &Delta; input cap: +5.0 % (A2)
- Pin access: B2 459&rarr;459 (weakest pin)
- Sites: 10&rarr;10

### dfxtp_2:

[<img src="docs/figures/layout/dfxtp_2_pair.png" width="100%" alt="dfxtp_2: stock and new layout">](docs/figures/layout/full/dfxtp_2_ours.svg)
Full size: [stock](docs/figures/layout/full/dfxtp_2_stock.svg), [new](docs/figures/layout/full/dfxtp_2_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;8.3 / &minus;9.5 %
- &Delta; input cap: +58.7 % (D)
- Pin access: CLK 704&rarr;Q 247 (weakest pin)
- Sites: 18&rarr;18

### dfxtp_4:

[<img src="docs/figures/layout/dfxtp_4_pair.png" width="100%" alt="dfxtp_4: stock and new layout">](docs/figures/layout/full/dfxtp_4_ours.svg)
Full size: [stock](docs/figures/layout/full/dfxtp_4_stock.svg), [new](docs/figures/layout/full/dfxtp_4_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;12.3 / &minus;13.5 %
- &Delta; input cap: +50.7 % (D)
- Pin access: CLK 704&rarr;442 (weakest pin)
- Sites: 20&rarr;20

### nand2_12 (vs nand2_8):

[<img src="docs/figures/layout/nand2_12_new.png" width="100%" alt="nand2_12: layout">](docs/figures/layout/full/nand2_12_ours.svg)

[<img src="docs/figures/schematic/nand2_12_new.png" width="100%" alt="nand2_12: schematic">](docs/figures/schematic/full/nand2_12_new.png)

Compared with stock nand2_8, the nearest stock cell:

[<img src="docs/figures/layout/nand2_12_pair.png" width="100%" alt="nand2_12: stock and new layout">](docs/figures/layout/full/nand2_12_ours.svg)
Full size: [stock](docs/figures/layout/full/nand2_12_stock.svg), [new](docs/figures/layout/full/nand2_12_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;40.6 / &minus;46.9 %
- &Delta; input cap: +48.1 % (A)
- Pin access: B 5373&rarr;met1 (weakest pin)
- Sites: 17&rarr;21

### nand2_16 (vs nand2_8):

[<img src="docs/figures/layout/nand2_16_new.png" width="100%" alt="nand2_16: layout">](docs/figures/layout/full/nand2_16_ours.svg)

[<img src="docs/figures/schematic/nand2_16_new.png" width="100%" alt="nand2_16: schematic">](docs/figures/schematic/full/nand2_16_new.png)

Compared with stock nand2_8, the nearest stock cell:

[<img src="docs/figures/layout/nand2_16_pair.png" width="100%" alt="nand2_16: stock and new layout">](docs/figures/layout/full/nand2_16_ours.svg)
Full size: [stock](docs/figures/layout/full/nand2_16_stock.svg), [new](docs/figures/layout/full/nand2_16_ours.svg)

- &Delta; delay, slowest arc (TT / SS &minus;40 &deg;C): &minus;42.4 / &minus;48.7 %
- &Delta; input cap: +107.2 % (A)
- Pin access: B 5373&rarr;met1 (weakest pin)
- Sites: 17&rarr;29

## Using the library in Genus and Innovus

```tcl
# Genus
source cadence/genus_fdsc.tcl
fdsc_read_libs ss_n40C_1v60_ccsnoise   ;# slowest corner; or ss_150C_1v60, tt_025C_1v80_ccsnoise, ...
read_hdl my.v; elaborate my_top
fdsc_dont_use
read_sdc my.sdc
syn_generic; syn_map; syn_opt
write_hdl > my_netlist.v
```

Innovus: [`cadence/examples/smoke/innovus.tcl`](cadence/examples/smoke/innovus.tcl) is a complete, tested flow
(floorplan, power, well taps, placement, CTS, routing, Quantus RC, fillers, GDS stream-out with the cell layouts
merged) using `cadence/innovus_fdsc.tcl` and `cadence/mmmc_fdsc.tcl`. Innovus 20 needs an OpenAccess older than
Virtuoso 25's: set `OA_HOME` for Innovus only. The scripts find the views through `fdsc_lib_dir` (`lib/`),
`fdsc_lef_dir` (`lef/`), `fdsc_qrc_dir` (`cadence/qrc/`) and `fdsc_gds_dir` (`gds/cells/`), all relative to the
repository.

Pegasus: `pegasus -drc -gds my_top.gds -top_cell my_top cadence/pegasus/sky130_full.pvl`, and
`pegasus -lvs ... cadence/pegasus/sky130_lvs.pvl` with a CDL netlist that includes `cdl/sky130_fd_sc_hs.cdl` (leave
out the device-free fill and tap cells and make the supply nets ports). Virtuoso: start in `cadence/oa/` (or
`INCLUDE cadence/oa/cds.lib`). Spectre: `cd spice && spectre inverter_ss.scs`.

**Tap interval.** `cadence/innovus_fdsc.tcl`, proc `fdsc_welltaps`:

```tcl
addWellTap -cell sky130_fd_sc_hs__tapvpwrvgnd_1 -cellInterval 13 -prefix WELLTAP
```

The widest cell Innovus can place is the interval minus the tap width (0.48 um): 12.52 um now. To raise it, change
`-cellInterval 13` to, for example, `-cellInterval 15` (14.52 um free). Before doing so, check SKY130's latch-up
tap-distance rule for the interval you choose, and rerun Pegasus DRC on the routed design. At 15 um these become
placeable: nand2_16 (13.92 um) and 20 stock cells: sdfsbp_1, sdfrtp_2, fah_2, edfxbp_1, dfbbn_2 (14.40 um);
sdfstp_1, sdfrtn_1, sdfrbp_1, fah_1, dfrbp_2 (13.92); sdfxbp_2, sdfrtp_1, dfrtp_4, dfbbn_1 (13.44); fahcin_1,
edfxtp_1, dfstp_4, dfsbp_2, dfbbp_1, bufbuf_16 (12.96). Still too wide at 15 um (14.88 to 18.24 um): sdfbbn_1/2,
sdfsbp_2, sedfxbp_1/2, sedfxtp_1/2/4, mux4_4, sdfstp_2/4, sdfbbp_1, fah_4, sdfrtp_4, sdfrbp_2.

**All 36 cells wider than the 12.52 um gap are don't-use in the shipped scripts**, so the default flow never picks a
cell it cannot place: the 35 stock cells above and nand2_16. 31 of them are matched by patterns the kit already had
(`*__sdf*`, `*__sed*`, `*__fah*`, `*__dfr*`, `*__dfs*`, `*__dfbb*`, `*__nand2_16`); `*__mux4_4 *__edfxbp_1
*__edfxtp_1 *__bufbuf_16` were added. To re-enable any of them, raise the tap interval (after the latch-up check) and
remove its pattern from both lists. A pattern such as `*__dfr*` also covers narrower cells of the same family;
remove only what you need.

**Don't-use list.** Proc `fdsc_dont_use` in both `cadence/genus_fdsc.tcl` and `cadence/innovus_fdsc.tcl` holds a Tcl
list of base-name patterns, for example `... *__macro* *__fah* *__nand2_16 *__mux4_4 ... *__bufbuf_16}`. Genus applies
`set_db <lib_cell> .dont_use true` to each match, Innovus `setDontUse <pattern> true`; Genus's list also has
`*__tap* *__fill* *__decap* *__diode*`. Keep the two lists in step.

- Exclude a cell for one run, after `fdsc_dont_use`: Genus `set_db [get_db lib_cells */sky130_fd_sc_hs__<cell>] .dont_use true`;
  Innovus `setDontUse sky130_fd_sc_hs__<cell> true`. Or add `*__<cell>` to both lists.
- Allow a cell: remove its pattern from both lists, or after `fdsc_dont_use` set it back (Genus `.dont_use false`,
  Innovus `setDontUse sky130_fd_sc_hs__<cell> false`). Example: to use nand2_16, raise the tap interval (above) and
  delete `*__nand2_16` from both lists.
- The stock versions of the 32 replaced cells are not in this library, so dont_use on a replaced cell removes that
  cell type entirely. For SkyWater's own cells use the base kit.

The Liberty files carry no dont_use attributes, so other flows see every cell, nand2_16 included.

**Antenna diode.** `sky130_fd_sc_hs__diode_2` is SkyWater's antenna diode cell. The kit's Liberty files had no entry
for it (SkyWater's timing views have none), so tools that pick antenna diodes from the Liberty, such as OpenROAD's
antenna repair, could not use it. B2.3 adds a Liberty group for it to every Liberty file: pin capacitance and leakage
measured with Spectre, no timing arcs. In the shipped Innovus script it is NanoRoute's antenna cell (proc
`fdsc_antenna`: `-routeAntennaCellName sky130_fd_sc_hs__diode_2`), and Genus's don't-use list (`*__diode*`) keeps it
out of synthesis.

## Regenerating the cells

[`python/`](python/README.md) has one script per cell, 34 in all, written with SolfEDA's cell IR at a pinned
commit: `python python/<cell>.py --out DIR` writes the cell's GDS and CDL, and `--compare .` checks it against
`gds/cells/`. Every script reproduces the shipped cell (an empty XOR on every layer, the same labels, bounding box
and top-cell name, and the same transistors as `cdl/sky130_fd_sc_hs.cdl`); `tests/check_generators.py` runs all 34.
Installing SolfEDA: [python/README.md](python/README.md).

## Repository layout

| Path | What |
|---|---|
| `lib/` | Liberty `sky130_fd_sc_hs__<corner>.lib.gz`: SS 150 C, SS 100 C, SS -40 C, TT 25 C, FF -40 C, Spectre values (B2.6), provenance of every cell group in `provenance_<corner>.json`; `stock_spectre/` SkyWater's cells at Spectre values ([README](lib/stock_spectre/README.md)); `open/` the open Liberty (SolfEDA + ngspice, four corners, [README](lib/open/README.md)) |
| `lef/` | tech LEF (`sky130_fd_sc_hs.tlef`, Innovus variant `sky130_fd_sc_hs_innovus.tlef`), cell LEF `sky130_fd_sc_hs_cells.lef`; `abstract/` Abstract Generator LEF |
| `gds/` | merged library GDS `sky130_fd_sc_hs.gds`; `cells/` one GDS per cell |
| `cdl/` | library CDL (LVS netlist) |
| `spice/` | `netlists/` schematic and `extracted/` Quantus-extracted netlists of every cell, `models/` Spectre transistor models, an example deck |
| `verilog/` | functional models |
| `cadence/` | Genus and Innovus setup and MMMC; `qrc/` (`qrcTechFile`, `sky130.ict`, Quantus layer setup and layer map); `pegasus/` DRC, LVS and antenna decks with test cases; `oa/` Virtuoso technology library, MOS PCells, `cds.lib` and the OA cell library; `abstract/` Abstract Generator replay; `examples/smoke/` Genus and Innovus example with results; `streamOut.map` |
| `python/` | the 34 SolfEDA cell generators, their helpers, `render_cells.py` and `pinaccess.py` (README pictures and pin access) |
| `docs/` | details, release notes, cell specifications, figures, maf32 data and the scripts that make them; `patches/` diffs against upstream files |
| `tests/`, `.github/workflows/` | tool-free CI checks (`bash tests/run_ci_checks.sh`) |
| `licenses/`, `LICENSE`, `NOTICE.md`, `VERSION`, `MANIFEST.sha256`, `CHANGELOG.md` | licenses, provenance, pinned sources, checksums (`sha256sum -c MANIFEST.sha256`), changes |

## License

This project's files and the base kit's files are MIT ([LICENSE](LICENSE)). Files derived from SkyWater's
`sky130_fd_sc_hs` and `sky130_fd_pr` and from Oklahoma State University's `sky130_cds` keep their Apache-2.0 license
([licenses/](licenses/)); [NOTICE.md](NOTICE.md) lists the sources, their pinned commits and every changed file.
