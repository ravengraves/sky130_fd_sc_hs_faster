# Release notes

sky130_faster is SkyWater's `sky130_fd_sc_hs` library for Cadence (built on the `sky130_fd_sc_hs` Cadence kit,
release 2026.11.27) with 32 cells replaced by faster designs and two new cells. B2.3 was its first public release;
B2.4 re-draws seven of the cells for router pin access; B2.5 re-draws seventeen with simpler layouts; B2.6 makes the Liberty
Spectre-referenced (absolute values, settle-window pin capacitance) and adds the stock cells at Spectre values. The versions
before B2.3 (B2, B2.1, B2.2) were internal; their changes are summarized here because the later releases contain them.

## sky130_faster 2026.12.05-B2.6: Spectre-referenced Liberty

**What changed against B2.5.** No layout changed: GDS, LEF, CDL, OA, extracted netlists and the Verilog are B2.5's.
The Liberty changed:

- **`lib/*.lib.gz` (five corners).** Every measured value is an absolute Spectre 25.1 (`+mt=1`) measurement on the
  Quantus field-solver extraction of the cell at the corner temperature; nothing is scaled to SkyWater's shipped
  tables ([details.md](details.md#what-changed-in-the-timing-reference-b26)). Per file, 306 of 379 cells:
  - the 34 cells of this project: the B2.5 records (both edges in one transient for the hand-drawn and resized cells,
    each edge from the DC state for mux2i_2, mux2i_4, mux4_2, nand2_12 and nand2_16), written as measured instead of
    as SkyWater's table x (ours / SkyWater's); power and leakage as in B2.5. SS 100 C now carries this measurement too,
    with power measured for this release (B2.5's SS 100 C file had uncalibrated timing and no power for these cells);
  - 255 of SkyWater's cells: the groups of the stock Spectre library (`lib/stock_spectre/`), same records and method;
  - 16 don't-use cells characterized for this release with the stock library's method (delay inverters and buffers,
    full adders fah / fahcin / fahcon, decap_4 / 8); the full adders' input (hidden) power cannot be sensitized and
    keeps SkyWater's value, as for the XOR cells;
  - diode_2: its B2.3 group.

  The other 73 don't-use cells keep SkyWater's data (listed in each header). The structure of every group is
  checked to equal B2.5's apart from the numbers. `lib/provenance_<corner>.json`: per cell, the source of its
  values and the sha256 of every record, netlist and GDS used.
- **Input pin capacitance: settle window,** the input charge from 0.25 ns (just before the input edge) until the
  cell has settled, at the fastest slew and no load, the maximum over the sensitizing states; Miller charge
  included. The ramp window of B2.5's open Liberty left it out and timed real paths 7 to 8 % fast.
- **`lib/stock_spectre/` (new):** SkyWater's 376 cells at the five corners, 287 characterized (the 285 flow cells and
  edfxtp_1 / edfxbp_1), the 89 don't-use cells with SkyWater's data; its README gives the method.
- **`lib/ccs/` removed;** **`lib/open/`:** settle-window pin capacitance, library names `_solfeda_B26`.

**Against B2.5's `lib/`** (median over cells of each cell's median ratio B2.6 / B2.5; delay = `cell_rise` /
`cell_fall` entries of at least 5 ps by load band):

| Corner | Cells | Delay, load < 5 fF | 5 to 20 fF | > 20 fF | Transition | Pin capacitance |
|---|---|---:|---:|---:|---:|---:|
| SS -40 C | SkyWater's cells (Spectre) | 1.322 | 1.239 | 1.172 | 1.165 | 1.302 |
| SS -40 C | the 34 cells | 1.313 | 1.163 | 1.092 | 1.119 | 1.281 |
| SS 150 C | SkyWater's cells (Spectre) | 1.331 | 1.255 | 1.151 | 1.168 | 1.279 |
| SS 150 C | the 34 cells | 1.315 | 1.207 | 1.097 | 1.143 | 1.280 |
| TT 25 C | SkyWater's cells (Spectre) | 1.354 | 1.243 | 1.145 | 1.118 | 1.282 |
| TT 25 C | the 34 cells | 1.342 | 1.178 | 1.077 | 1.076 | 1.283 |
| FF -40 C | SkyWater's cells (Spectre) | 1.368 | 1.247 | 1.134 | 1.110 | 1.295 |
| FF -40 C | the 34 cells | 1.364 | 1.184 | 1.079 | 1.073 | 1.292 |
| SS 100 C | SkyWater's cells (Spectre) | 1.325 | 1.256 | 1.159 | 1.175 | 1.285 |
| SS 100 C | the 34 cells | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

The 73 cells that keep SkyWater's data are 1.000 everywhere. At SS 100 C the 34 cells are unchanged (median): B2.5's SS 100 C
file already carried their uncalibrated Spectre measurement (now joined by measured power). The ratio is largest at
light load, where a cell's own parasitics dominate its delay, and smaller toward large loads.

**Checks.** The four flow corners of the 287 stock cells equal the earlier stock build exactly (comments aside); the
B2.6 files equal a first build from that earlier stock library in every cell but the 18 added (the 16 above and the
two enable flip-flops). Genus reads every file with 0 errors. CI: the Liberty digest now records B2.6 and every
cell group must carry a Spectre note or be listed as SkyWater's data.

**maf32.** Re-run with Spectre Liberty on both sides (README "Results"; [details.md](details.md#maf32-results-in-full)):
at the common 7.0 ns target the best clean trial is 6.463 ns against stock's 6.898 ns (-6.3 %); the tightest clean
target 6.6 ns against 6.8 ns.

## sky130_faster 2026.12.02-B2.5: seventeen cells re-drawn with simpler layouts

**What changed against B2.4.** Seventeen of the eighteen hand-drawn cells of this project are re-drawn with simpler
layouts: inv_2, nand2_1, nand2_2, nand2_8, nand3_2, nand4_2, and2_2, and2_4, xor2_2, xor2_4, mux2i_2, mux2i_4, mux4_2,
dfxtp_2, dfxtp_4, nand2_12 and nand2_16. inv_4 and the sixteen resized SkyWater layouts are unchanged. New in each of
the seventeen cells:

- the cell GDS (`gds/cells/`) and its structure in `gds/sky130_fd_sc_hs.gds`;
- the LEF macro (`lef/sky130_fd_sc_hs_cells.lef`; Abstract Generator, then the B2.3 post-processing);
- the OA layout view (`cadence/oa/sky130_fd_sc_hs/<cell>/layout/`);
- the extracted netlist (`spice/extracted/`, conventional Quantus rc_coupled at 150 C);
- the cell group in all eight Liberty files: timing re-characterized by the method of the cell's B2 tables (mux2i_2,
  mux2i_4, mux4_2: each output edge from the DC state; nand2_12, nand2_16: this release's nand2_8 table at equal
  electrical effort), referenced to SkyWater's shipped tables; power by the B2.3 physical method;
- the generator (`python/<cell>.py` and the shared modules): the defaults draw the B2.5 cell and `build(**B24)` the
  B2.4 cell (nand2_8, nand2_12, nand2_16: `build(**{**RELEASED, **B24})`), checked against the B2.4 GDS.

Transistors (count, W, L and nets), pin names, pin layers and footprints are as in B2.4: the CDL, `spice/netlists/` and
the Verilog models are unchanged. Every other cell is unchanged in every view (Liberty: `tests/check_release.py
digest`).

**Why, and the two rules.** The user asked for the hand cells to be re-drawn simpler and faster, and then for cleanups
that cost little speed. A re-draw was adopted under one of two rules, measured with SolfEDA's extraction and ngspice
at TT, SS -40 C, SS 100 C, SS 150 C and FF -40 C, in context: a real driver, the wire to the cell, the cell, and the
median and 90th-percentile loads that maf32's netlists put on it.

- **Simpler and faster:** no more transistors, no new layer, fewer polygons plus vertices on the drawn layers, fewer
  bends of poly and li1, no longer poly and li1 wiring, and the slowest arc and the mean over all arcs faster at every
  corner. inv_2, nand2_1, nand3_2, nand4_2, and2_2, and2_4 and xor2_2 passed; dfxtp_4 was taken by the user's
  decision (0.2 to 0.4 % faster and fewer vertices, but not fewer bends).
- **Cleanup at minimal loss:** a simpler or more robust drawing (pins on the routing grid, flush contact pads, poly
  plates, a second ground contact, more poly-to-diffusion slack) whose slowest arc and mean lose at most 0.3 % at any
  corner, with pin landings and DRC margin not lower. nand2_2, nand2_8, nand2_12, nand2_16, xor2_4, mux2i_2, mux2i_4,
  mux4_2 and dfxtp_2 were adopted this way, and the second pass of and2_2, and2_4, xor2_2 and dfxtp_4.

**What changed in the layouts:**

| Cell | Change |
|---|---|
| inv_2 | Y is one plain li1 strip (the landing pad between the rows, which gave off-grid positions only, is gone); pin A is one rectangle over two met1 tracks |
| nand2_1 | A and B are plain pads over two met1 tracks each (two on-grid landings instead of one); a plain strip on the Y junction; the poly contacts 65 nm higher |
| nand2_2 | A and B are plain U-shaped inputs on the routing grid (three on-grid landings each instead of one); a second VGND contact |
| nand2_8, nand2_12, nand2_16 | the poly contact pads are flush with their columns (an L instead of a cross), except single columns that stay centred |
| nand3_2 | two contacts instead of three on each p-row Y junction; the A bar 80 nm higher and the C bar on a met1 track; plain n-row strips |
| nand4_2 | two contacts instead of three on each of the four p-row Y junctions; flush contact pads on A, B and C |
| and2_2 | a plain X strip; a 450 nm poly plate between the inverter gates (a 170 nm bar before); two contacts instead of three on the p junctions of M and X; more poly-to-diffusion slack |
| and2_4 | a poly plate under the PMOS row joins the four inverter gates; two contacts on the p junctions of M and X; M routed between the rows; flush B pads |
| xor2_2 | poly plates on G and B; two contacts on the p junctions of G and X |
| xor2_4 | poly plates as tall as the pads |
| mux2i_2, mux2i_4 | the S pin on the routing grid (one on-grid landing, none before) |
| mux4_2 | the A0, A2 and S0 pins on the routing grid |
| dfxtp_2, dfxtp_4 | poly plates on the Q driver and the slave gates; plain met1 legs; pin landings. dfxtp_4 also has a wide met1 leg on the mb node: there the met1 spacing is 170 nm instead of 215 nm (rule 140 nm) |

Two contacts instead of three on a p-row junction between two gates: one P+ contact is about 600 ohm, but each
contact also adds about 0.1 fF to the junction, most of it towards the two gates beside it; on these cells the
capacitance costs more than the resistance gives. A junction that carries the output current in series keeps three.

**Legal via positions** (`python/pinaccess.py` on the LEF, as in B2.4: an mcon with a met1 landing at least 0.14 um from all other met1, on a 10 nm grid; the pins whose count changed):

| Cell | Pin | SkyWater | B2.4 | B2.5 |
|---|---|---:|---:|---:|
| inv_2 | A | 544 | 544 | **456** |
| inv_2 | Y | 3,071 | 707 | **204** |
| nand2_1 | A | 357 | 340 | **342** |
| nand2_1 | B | 357 | 340 | **342** |
| nand2_1 | Y | 1,849 | 259 | **539** |
| nand2_2 | A | 459 | 644 | **1,260** |
| nand2_2 | B | 1,485 | 1,013 | **985** |
| nand2_8 | A | 7,046 | 463 | **457** |
| and2_2 | A | 544 | 774 | **736** |
| and2_2 | X | 1,344 | 1,584 | **160** |
| and2_4 | B | 918 | 178 | **184** |
| mux2i_2 | S | 3,744 | 294 | **987** |
| mux2i_4 | S | 4,460 | 294 | **1,086** |
| mux4_2 | A0 | 357 | 816 | **720** |
| mux4_2 | A2 | 1,188 | 816 | **720** |
| mux4_2 | S0 | 3,650 | 1,476 | **1,804** |
| dfxtp_2 | Q | 2,536 | 233 | **247** |

inv_2 Y and and2_2 X lost the landing pads that gave off-grid positions only (li1 over the gate poly); every pin keeps its on-grid landings, and inv_2 A and nand2_1 A / B now cover two met1 tracks each. The inputs moved onto the routing grid gained (nand2_2 A, mux2i S, mux4_2 S0). The other pins are unchanged. Every li1 signal pin of the 34 cells still has at least 126 positions (mux2i_2 Y).

**Checks** (Cadence kit 2026.11.27): Pegasus DRC in a tapped row 0 of 127, LVS MATCH at -40, 25, 100 and 150 C
(the extractions), antenna 0 of 13, for every re-drawn cell; LEF pin shapes equal the GDS pin shapes, li1 / mcon /
met1 fully covered, gate antenna areas equal to the CDL; OA `strmin` without errors.

**Timing against the B2.4 cells** (Spectre, 60 ps input, 5 and 20 fF, Quantus field-solver extraction; worst delay
over every arc and both loads, flip-flops CLK to Q; the input charge of the pin that changed most, mean of rise and
fall):

| Cell | Worst delay SS -40 / SS 150 / TT / FF -40 | Input charge, largest pin change |
|---|---|---|
| inv_2 | &minus;0.11 % / &minus;0.11 % / &minus;0.08 % / &minus;0.08 % | &minus;0.35 % (A) |
| nand2_1 | &minus;0.14 % / &minus;0.14 % / &minus;0.16 % / &minus;0.18 % | &minus;0.40 % (A) |
| nand2_2 | 0.00 % / &minus;0.67 % / &minus;0.03 % / &minus;0.05 % | +0.90 % (B) |
| nand2_8 | +0.03 % / +0.02 % / +0.04 % / +0.03 % | +0.34 % (B) |
| nand3_2 | &minus;0.96 % / &minus;1.23 % / &minus;0.56 % / &minus;0.41 % | &minus;2.71 % (A) |
| nand4_2 | &minus;1.00 % / &minus;1.37 % / &minus;0.60 % / &minus;0.35 % | &minus;2.86 % (A) |
| and2_2 | &minus;1.38 % / &minus;1.25 % / &minus;1.12 % / &minus;0.89 % | &minus;2.07 % (B) |
| and2_4 | &minus;2.00 % / &minus;1.86 % / &minus;1.79 % / &minus;1.73 % | &minus;2.44 % (A) |
| xor2_2 | &minus;1.56 % / &minus;1.51 % / &minus;1.43 % / &minus;1.28 % | &minus;2.42 % (B) |
| xor2_4 | &minus;0.14 % / &minus;0.08 % / &minus;0.09 % / &minus;0.11 % | +0.05 % (B) |
| mux2i_2 | &minus;0.02 % / &minus;0.02 % / &minus;0.01 % / &minus;0.01 % | +0.17 % (S) |
| mux2i_4 | +0.03 % / +0.03 % / +0.04 % / +0.05 % | +0.13 % (S) |
| mux4_2 | 0.00 % / 0.00 % / 0.00 % / 0.00 % | &minus;0.14 % (A0) |
| dfxtp_2 | +0.13 % / +0.10 % / +0.09 % / +0.07 % | +0.06 % (CLK) |
| dfxtp_4 | &minus;0.07 % / &minus;0.15 % / &minus;0.22 % / &minus;0.32 % | +0.18 % (CLK) |
| nand2_12 | &minus;0.04 % / &minus;0.06 % / &minus;0.03 % / &minus;0.04 % | +0.24 % (B) |
| nand2_16 | &minus;0.09 % / &minus;0.11 % / &minus;0.07 % / &minus;0.07 % | +0.24 % (B) |

**Liberty against B2.4** (re-characterized; delay mean over the table entries and the change of the largest delay
inside max_transition; pin capacitance of the TT file, written in steps of 0.01 fF, so changes under about 0.4 % do
not show):

| Cell | Delay mean SS -40 / SS 150 / TT / FF -40 | Largest delay, change (SS -40 / TT) | Pin capacitance (TT) |
|---|---|---|---|
| inv_2 | &minus;0.10 % / &minus;0.14 % / &minus;0.10 % / &minus;0.09 % | &minus;0.01 % / &minus;0.01 % | A &minus;0.38 % |
| nand2_1 | &minus;0.07 % / &minus;0.13 % / &minus;0.09 % / &minus;0.08 % | &minus;0.06 % / &minus;0.08 % | A 0.00 %, B 0.00 % |
| nand2_2 | &minus;0.40 % / &minus;0.33 % / &minus;0.50 % / &minus;0.62 % | 0.00 % / 0.00 % | A +0.39 %, B +0.80 % |
| nand2_8 | +0.01 % / +0.01 % / +0.01 % / +0.01 % | 0.00 % / 0.00 % | A +0.13 %, B +0.07 % |
| nand3_2 | &minus;0.68 % / &minus;0.95 % / &minus;0.59 % / &minus;0.37 % | +0.01 % / +0.25 % | A &minus;2.41 %, B &minus;2.48 %, C &minus;1.49 % |
| nand4_2 | &minus;0.81 % / &minus;1.21 % / &minus;0.70 % / &minus;0.59 % | &minus;0.02 % / +0.20 % | A &minus;2.17 %, B &minus;2.44 %, C &minus;1.82 %, D &minus;1.80 % |
| and2_2 | &minus;0.90 % / &minus;0.92 % / &minus;0.66 % / &minus;0.46 % | &minus;0.14 % / +0.58 % | A &minus;1.60 %, B &minus;1.87 % |
| and2_4 | &minus;1.32 % / &minus;1.30 % / &minus;1.06 % / &minus;0.90 % | &minus;0.24 % / +0.39 % | A &minus;2.33 %, B &minus;1.79 % |
| xor2_2 | &minus;1.05 % / &minus;1.17 % / &minus;0.87 % / &minus;0.82 % | &minus;0.08 % / +0.21 % | A 0.00 %, B &minus;1.89 % |
| xor2_4 | &minus;0.04 % / &minus;0.05 % / &minus;0.05 % / &minus;0.05 % | &minus;0.01 % / &minus;0.01 % | A 0.00 %, B 0.00 % |
| mux2i_2 | 0.00 % / 0.00 % / 0.00 % / 0.00 % | 0.00 % / 0.00 % | A0 0.00 %, A1 0.00 %, S +0.10 % |
| mux2i_4 | +0.01 % / +0.01 % / +0.01 % / +0.01 % | 0.00 % / 0.00 % | A0 0.00 %, A1 0.00 %, S +0.12 % |
| mux4_2 | 0.00 % / 0.00 % / 0.00 % / 0.00 % | 0.00 % / 0.00 % | A0 0.00 %, A1 0.00 %, A2 0.00 %, A3 0.00 %, S0 +0.10 %, S1 0.00 % |
| dfxtp_2 | +0.08 % / +0.06 % / +0.04 % / +0.03 % | +0.02 % / 0.00 % | CLK 0.00 %, D 0.00 % |
| dfxtp_4 | &minus;0.05 % / &minus;0.10 % / &minus;0.19 % / &minus;0.32 % | &minus;0.03 % / &minus;0.04 % | CLK 0.00 %, D 0.00 % |
| nand2_12 | &minus;0.02 % / &minus;0.03 % / &minus;0.01 % / &minus;0.02 % | &minus;0.02 % / 0.00 % | A &minus;0.04 %, B +0.18 % |
| nand2_16 | &minus;0.04 % / &minus;0.05 % / &minus;0.04 % / &minus;0.03 % | 0.00 % / 0.00 % | A &minus;0.09 %, B +0.10 % |

With two contacts instead of three on a junction, the resistance there grows; it matters where the load is largest.
The largest entry of each table (slowest input, largest load) is up to +0.6 % at TT and +1.3 % at FF -40 C (and2_2,
and2_4), while the entries near maf32's loads (5 and 20 fF above) are faster. Flip-flop setup and hold tables: of
4,000 entries (two cells, five corners), 22 change by more than 3 ps against B2.4, all at a clock or data slew of 0.75
ns or more, where the tables step between settling modes (largest: hold &minus;11.7 ps, dfxtp_2 at SS -40 C, 1 ns data
slew). Minimum clock pulse widths (min_pulse_width_high / _low): equal to B2.4's or one 0.7 ps step of the search longer, at every corner.

**and2_2 leakage.** B2.3 measured the re-drawn and2_2 with Spectre's default gmin (1e-12 S), not the 1e-18 S of every
other cell; that put a floor of a few pA under its leakage. B2.5 measures it like the others: &minus;10 % at TT, and
0.0176 -> 0.00038 nW at SS -40 C, where the floor dominated.

**Open Liberty** (`lib/open/`, library names now `_solfeda_B25`): the 17 cells are characterized again by the same
SolfEDA extraction and ngspice method at TT, SS -40 C, SS 150 C and FF -40 C, and their groups replace B2.4's; the
other 259 groups are byte-identical to the B2.4 files. Before reuse, each result was checked to come from the
released GDS with the B2.4 build's measurement subsets, and the same machine's B2.4 results of the 18 hand-drawn cells
reproduce the B2.4 groups byte for byte. Open B2.5 against open B2.4: delay means -1.3 to +0.07 % per corner, pin
capacitance -1.6 to +1.0 %, the largest table entry of and2_2 and and2_4 up to +1.4 % at FF -40 C: the same pattern
as `lib/`. Details: [lib/open/README.md](../lib/open/README.md).

## sky130_faster 2026.12.01-B2.4: seven cells re-drawn for router pin access; nand4_2 faster than stock at every arc

**What changed against B2.3.** Seven cells of this project are re-drawn so that a router can land a contact on every
signal pin in many places: and2_4, dfxtp_2, dfxtp_4, mux4_2, nand2_2, nand4_2 and xor2_4, every cell with a signal pin
on li1 under 100 legal via positions (nand4_2 D had one). nand4_2 is also made faster: its slowest arc was slower than
SkyWater's in B2.3, and B2.4 draws it on SkyWater's 10 sites (B2.3: 9) with more contacts where that arc needed them.
New in each of the seven cells:

- the cell GDS (`gds/cells/`) and its structure in `gds/sky130_fd_sc_hs.gds`;
- the LEF macro (`lef/sky130_fd_sc_hs_cells.lef`; Abstract Generator, then the B2.3 post-processing);
- the OA layout view (`cadence/oa/sky130_fd_sc_hs/<cell>/layout/`);
- the extracted netlist (`spice/extracted/`, conventional Quantus rc_coupled at 150 C);
- the cell group in all eight Liberty files: timing re-characterized by the method of the cell's B2 tables (mux4_2:
  each output edge from the DC state), referenced to SkyWater's shipped tables; power by the B2.3 physical method;
- the generator (`python/<cell>.py`, `python/_dfxtp.py`): `pin_access=True` (the default) draws the B2.4 cell,
  `pin_access=False` the B2.3 cell byte for byte (nand4_2: `build(sites=9, a_inset=140, pin_access=False)`).

Transistors (count, W, L and nets: the CDL subcircuits and `spice/netlists/` are unchanged), pin names and pin layers
are as in B2.3; so are the footprints except nand4_2's (4.32 -> 4.80 um, SkyWater's width; Liberty area 14.3856 ->
15.984 um2, SkyWater's). Every other cell is unchanged in every view (Liberty: `tests/check_release.py digest`).

**Why.** OpenROAD's detailed router reaches an li1 pin through an mcon with a met1 landing that must clear every other
met1 shape by 0.14 um. Where the pin is a small li1 pad under or beside the cell's own met1 wiring, only a few
positions are legal (17 on the flip-flops' CLK and D, 1 on nand4_2 D), and a router that misses them leaves met1
shorts or spacing violations until it finds them; and2_2 was re-drawn in B2.3 for this reason. In a maf32 run of B2.3
in OpenROAD (below), the violations that lasted longest in detailed routing were at nand2_2 instances.

**What changed in the layouts.** No transistor moved except in nand4_2; li1 (and in the flip-flops one internal
connection) changed:

| Cell | Change |
|---|---|
| and2_4 | pin A: an li1 block between the B pads, up to 0.17 um below the p-row contacts, clear of the internal met1 |
| dfxtp_2, dfxtp_4 | CLK: the pad grown along y between the supply contacts. D: the clock wire from the c inverter's p drain to the master pass gate, which ran just above the D pad, is replaced by a short met1 strap over the inverter's own contacts; the D pad grows up into the freed space |
| mux4_2 | the four data pads widened (0.17 -> 0.31 to 0.33 um); the S0 pad widened and lengthened |
| nand2_2 | li1 added to A (between its stub and B's pad) and to B (its right pad, between the rows) |
| nand4_2 | the escape of D widened between the met1 bars; on 10 sites, the supply junction between the two D gates is 0.61 um wide and carries two columns of contacts on the PMOS side (it had two contacts) |
| xor2_4 | the A wire 50 nm lower, where a landing clears the met1 above and below it; the n contacts under it end 50 nm lower |

**Legal via positions** (`python/pinaccess.py` on the LEF: an mcon with a met1 landing at least 0.14 um from all other
met1, on a 10 nm grid; "met1": the pin is drawn on met1 and reached directly):

| Cell | Pin | SkyWater | B2.3 | B2.4 |
|---|---|---:|---:|---:|
| and2_4 | A | 289 | 17 | **693** |
| dfxtp_2 | CLK / D | 704 / 753 | 17 / 17 | **442 / 612** |
| dfxtp_4 | CLK / D | 704 / 1,310 | 17 / 17 | **442 / 612** |
| mux4_2 | A0 / A1 / A2 / A3 | 357 / 306 / 1,188 / 306 | 48 / 48 / 48 / 48 | **816 / 576 / 816 / 720** |
| mux4_2 | S0 | 3,650 | 20 | **1,476** |
| nand2_2 | A / B | 459 / 1,485 | 92 / 59 | **644 / 1,013** |
| nand4_2 | D | 2,160 | 1 | **232** |
| xor2_4 | A | 5,154 | 88 | **617** |

The other pins of these cells are unchanged (and2_4 B 178, X met1; dfxtp Q 233 / 557; mux4_2 S1 met1, X 369; nand2_2
Y, nand4_2 A / B / C / Y and xor2_4 X met1; xor2_4 B 436). Every li1 signal pin of the 34 cells now has at least 126
positions (mux2i_2 Y).

**Checks** (Cadence kit 2026.11.27): Pegasus DRC in a tapped row 0 of 127, LVS MATCH at -40, 25 and 150 C, antenna 0 of
13, for every re-drawn cell, and an independent repeat of DRC and antenna; LEF pin shapes equal the GDS pin shapes,
li1 / mcon / met1 fully covered, gate antenna areas equal to the CDL; OA `strmin` without errors.

**Timing against the B2.3 cells** (Spectre, 60 ps input, 5 and 20 fF, Quantus field-solver extraction; worst delay over
every arc and both loads, flip-flops CLK to Q; input charge per pin, the larger of rise and fall):

| Cell | Worst delay SS -40 / SS 150 / TT / FF -40 | Input charge, largest pin change |
|---|---|---|
| and2_4 | +0.01 % / &minus;0.01 % / 0.00 % / +0.04 % | +2.56 % (A) |
| dfxtp_2 | +0.23 % / +0.18 % / +0.18 % / +0.18 % | +1.34 % (D) |
| dfxtp_4 | +0.06 % / +0.16 % / +0.17 % / +0.17 % | +1.24 % (D) |
| mux4_2 | +0.26 % / +0.21 % / +0.23 % / &minus;0.01 % | +1.77 % (A0) |
| nand2_2 | &minus;0.02 % / &minus;0.03 % / &minus;0.03 % / &minus;0.02 % | +0.81 % (B) |
| nand4_2 | &minus;6.24 % / +0.12 % / &minus;7.72 % / &minus;8.32 % | +1.69 % (A) |
| xor2_4 | +0.04 % / &minus;0.01 % / 0.00 % / +0.01 % | +0.10 % (A) |

**Liberty against B2.3** (re-characterized; delay mean over the table entries and the change of the largest delay
inside max_transition; pin capacitance of the TT file):

| Cell | Delay mean SS -40 / SS 150 / TT / FF -40 | Largest delay, change (SS -40 / TT) | Pin capacitance (TT) |
|---|---|---|---|
| and2_4 | +0.04 % / +0.05 % / +0.04 % / +0.04 % | +0.01 % / +0.02 % | A +2.58 %, B +0.36 % |
| dfxtp_2 | +0.11 % / +0.09 % / +0.09 % / +0.13 % | +0.02 % / +0.01 % | CLK +1.24 %, D +1.40 % |
| dfxtp_4 | +0.12 % / +0.10 % / +0.11 % / +0.15 % | +0.04 % / +0.04 % | CLK +1.22 %, D +1.12 % |
| mux4_2 | +0.03 % / +0.03 % / +0.03 % / +0.03 % | +0.10 % / +0.09 % | A0 +1.83 %, A1 +1.48 %, A2 +0.73 %, A3 +0.72 %, S0 +1.45 %, S1 +0.18 % |
| nand2_2 | 0.00 % / 0.00 % / &minus;0.01 % / &minus;0.01 % | +0.02 % / +0.01 % | A +0.19 %, B +0.81 % |
| nand4_2 | &minus;0.40 % / &minus;0.30 % / &minus;0.59 % / &minus;0.72 % | +0.16 % / &minus;3.25 % | A +1.38 %, B +0.16 %, C +0.66 %, D +1.28 % |
| xor2_4 | &minus;0.01 % / &minus;0.01 % / 0.00 % / 0.00 % | +0.01 % / 0.00 % | A +0.11 %, B &minus;0.12 % |

Flip-flop setup and hold tables: of 4,000 entries (two cells, five corners), 36 change by more than 3 ps against B2.3, all at a clock or data slew of 0.5 ns or more, where the tables already step between two settling modes (largest: hold +14 ps at SS -40 C; one dfxtp_4 setup entry at SS 150 C 43 ps lower, on that step). Minimum pulse widths change by at most +0.4 %. Leakage is unchanged (same transistors); the mean internal energy of a cell group moves by -1.3 to +2.0 %.

**nand4_2 against SkyWater's** (the reason it is now 10 sites wide). Its slowest arc is the rise from D, the input next
to ground, which must also charge the stack's inner nodes; both D PMOS take their current through the one supply
junction between them, which had two contacts in B2.3. Spectre, slowest arc over the four inputs and both loads,
against SkyWater's nand4_2:

| Corner | B2.3 (9 sites) | B2.4 (10 sites) |
|---|---:|---:|
| SS 1.60 V -40 C | +2.0 % | **-4.5 %** |
| SS 1.60 V 150 C | -23.8 % | -23.8 % |
| TT 1.80 V 25 C | -21.0 % | -27.2 % |
| FF 1.95 V -40 C | -7.9 % | -15.7 % |

Narrower NMOS on 9 sites also fixed the D rise (0.74 um: -2.7 % at SS -40 C) but slowed the fall arcs by up to 15 %
against B2.3; two contact columns on both sides of the junction gave the same speed with 5 % more D capacitance.

**Router check.** maf32 in OpenROAD (ORFS) at 6.0 ns, TT implementation, B2's Genus netlist (it instantiates all seven
cells: nand2_2 3,261 times, dfxtp_2 442, and2_4 328, nand4_2 128, dfxtp_4 32, xor2_4 21, mux4_2 once), once with
B2.3's and once with B2.4's LEF and GDS of the seven cells, everything else identical:

| | B2.3 cells | B2.4 cells |
|---|---:|---:|
| Detailed-route violations, final | 0 | 0 |
| First routing pass: iterations to 0 | 16 | 12 |
| Violations at the seven cells after 5 / 10 / 15 iterations | 17 / 7 / 1 | 0 / 0 / - |
| Same at 70 % utilization (instead of 55 %): iterations to 0 | 17 | 14 |
| At 70 %: violations at the seven cells after 5 / 10 / 15 iterations | 26 / 7 / 0 | 13 / 0 / 0 |
| Setup WNS, TT (6.0 ns) | +0.901 ns | +0.914 ns |

A route test of 24 instances of each of the seven cells, randomly connected, routes without violations at 70 and 75 %
utilization with either version (B2.4: 4 and 6 + 4 iterations; B2.3: 6 and 6).

## sky130_faster 2026.11.30-B2.3: physical power; and2_2 re-drawn for pin access; diode_2 in the Liberty

**What changed against B2.2.** Power data, the and2_2 cell and a Liberty entry for diode_2 (both below):

- every `internal_power` table, every `leakage_power` state and `cell_leakage_power` of the measured cells, in the
  four Liberty files the flow reads (`lib/sky130_fd_sc_hs__{tt_025C_1v80_ccsnoise,ss_n40C_1v60_ccsnoise,ss_150C_1v60,ff_n40C_1v95_ccsnoise}.lib.gz`)
  and in `lib/ccs/` (TT, SS -40 C, FF);
- and2_2: every view (re-drawn layout, re-characterized timing and power);
- diode_2: a new Liberty group in every Liberty file;
- comments in the Liberty files and in `cadence/*.tcl`, these notes, `README.md`, `NOTICE.md`, `VERSION`,
  `MANIFEST.sha256`, `docs/`.

Every timing table and every other attribute, layout, netlist, LEF and script of the other cells is byte-identical
to B2.2: per cell, the text without its power groups and comments is identical, and every `timing` group is
identical (`tests/check_release.py digest` repeats this check against digests recorded from B2.2).
`sky130_fd_sc_hs__ss_100C_1v60.lib.gz` keeps its power data (no measurement at 100 C; the flow does not read that
file): SkyWater's for the stock cells, none for the 34 cells of this project, as in B2.2.

**Why.** B2.1 and B2.2 gave the 34 cells SkyWater's shipped power x (our cell / our measurement of SkyWater's cell),
the rule of the timing tables. That inherits SkyWater's numbers, and SkyWater's power is not a physical measurement:

- cell leakage at SS -40 C is a median 3,400 times the TT value in the shipped files (SS 150 C 20,000 times, FF -40 C
  8,200 times), where sub-threshold leakage at -40 C should be far below TT (SkyWater's inv_1 at SS -40 C: 221 nW;
  measured: 0.00013 nW);
- within a family the shipped leakage is mostly a constant offset rather than proportional to the drive (inv_1 to
  inv_16 at TT: 0.16, 0.15, 0.12, 0.13, 0.17 nW);
- SkyWater's input-pin (hidden) energy per input cycle is about twenty times what we measure (median 0.016 against
  0.0007 pJ at TT) and rises steeply with input slew (nand2_1 from 0.002 to 0.032 pJ, where the measurement stays
  flat), most likely because it includes the charging of the input pin itself, which a place-and-route tool already
  counts as switching power.

Every power number B2.3 writes is therefore an absolute Spectre measurement, with no scaling to SkyWater's values.

**What was measured.**
- the 34 cells of this project (32 replaced, nand2_12, nand2_16);
- 253 of SkyWater's own cells, each on SkyWater's layout extracted with the same Quantus field solver: with
  the 34, every cell the shipped Genus script may use (287 cells);
- **kept from SkyWater (flagged):** the 91 cells that were not characterized, all don't-use in the shipped scripts
  (latches, scan and asynchronous set / reset flip-flops, tristate cells, clock- and metal-delay cells, fah, decap,
  and the enable flip-flops edfxtp_1 and edfxbp_1); the SS 100 C file (above); and the input-pin internal power of
  XOR / XNOR cells: every input change switches the output, so no quiet state exists to measure it, and these
  groups keep SkyWater's shipped tables (for this project's XOR / XNOR cells, those of the stock cell, as in B2.2).
  A design that uses the uncharacterized cells mixes two power scales.

**Method.** Spectre 25.1, one thread, the kit's `sky130_digital_{tt,ss,ff}` models at the corner temperature, on the
Quantus field-solver extraction at that temperature (the extractions the timing was characterized on).
- Output-pin energy: each input edge in its own transient from the DC state, side inputs from the group's `when`;
  internal energy E = supply energy - leakage x window, minus C VDD^2 for a rising output; written in SkyWater's
  convention rise_power = E + C VDD^2 / 2, fall_power = E - C VDD^2 / 2 (confirmed on the shipped tables, whose slope
  over load is +-VDD^2 / 2 to within 1 %).
- Input-pin (hidden) energy: the pin toggles at a side-input state where no output changes; E = supply energy -
  leakage x window.
- Measured at a 7 x 7 subset of each table (slew x load, up to the pin's max_capacitance); the other points by
  monotone (PCHIP) interpolation along load (linear extrapolation past the last measured load), then along slew.
  Checked against a direct full-grid measurement of nand2_8, mux2i_2 and dfxtp_2, this project's cells and
  SkyWater's, at TT and SS -40 C (9,276 points): largest error 0.013 pJ, mean at most 0.0014 pJ, the largest at the
  largest loads where the full grid itself scatters by +-0.01 pJ from one slew to the next (under 1 % of the
  C VDD^2 / 2 the table carries there).
- Leakage per `when` state at the DC operating point, every pin on its own source, leakage = VDD x (I_VPWR + I_VPB),
  with Spectre's gmin and iabstol at 1e-18 (the defaults, 1e-12 S and 1 pA, put a floor under these femto- to
  picoampere states and would overstate leakage at SS -40 C 20 to 3,000 times; iabstol 1e-20 and reltol 1e-6 give
  the same values, and the pin currents balance). Two cells did not converge at gmin 1e-18 at SS -40 C, a222oi_2 and
  nor3_4; they use gmin 1e-16, where 1e-15 differs by 7 %. Combinational cells: one DC analysis per state.
  Flip-flops: per state a 6 ns transient loads D (a CLK pulse, then CLK at the state's level); its final node
  voltages seed a DC analysis at the state's levels, so the stored value is the captured one (checked: V(Q) = D)
  and every body and well node is at its DC value. This also measures the CLK = 1 states that B2.2 could not settle
  in a transient (dfxtp_2 at TT: 0.41 / 1.34 / 0.72 / 1.68 nW for !D&!CLK / !D&CLK / D&!CLK / D&CLK).
  cell_leakage_power = the mean of the states.

**Leakage against SkyWater's.** Measured cell leakage / SkyWater's, median over the 253 stock cells [10th, 90th
percentile]: TT 6.8 [2.4, 15]; SS 150 C 0.0030 [0.0021, 0.0046]; FF -40 C 0.00076 [0.00045, 0.0018]; SS -40 C
1.5e-6 [8e-7, 2.3e-6]. Against B2.2: nand2_1 at TT 0.031 -> 0.049 nW, dfxtp_2 at TT 0.25 -> 1.04 nW.

**Effect in maf32** (B2.3's trials, [details.md](details.md#b23s-maf32-trials-history); the same routed designs
re-powered): with the physical Liberty, total power at TT is 6 % lower for stock (77.5 -> 72.9 mW) and 14 % lower for
this library (136.3 -> 116.9 mW) than with each run's own Liberty, almost all of it internal power. At SS 150 C the
own Liberty's leakage alone was 36 mW (stock) and 51 mW (this library), against 0.08 and 0.12 mW measured. The runs
used the B2.2 and2_2 layout.

### diode_2 added to the Liberty files

`sky130_fd_sc_hs__diode_2`, SkyWater's antenna diode cell, is in the kit's LEF, GDS and CDL but had no entry in any
Liberty file: the kit writes its Liberty from SkyWater's timing views, which have none for it. Tools that pick their
antenna-diode cell from the Liberty (OpenROAD's antenna repair, for example) could therefore not use it. B2.3 adds
one `cell ("sky130_fd_sc_hs__diode_2")` group to every Liberty file (the five corners and `lib/ccs/`), at its sorted
position. The cell's layout, LEF, CDL and GDS are SkyWater's, unchanged; its Liberty entry is this project's
characterization:

- **Device.** One `diode_pw2nd` junction (n+ diffusion in the p-well: anode VNB, cathode DIODE); VGND, VPWR and VPB
  connect to no device. Pegasus LVS with this kit's deck matches. Quantus field-solver extraction at the corner
  temperature: junction area 0.6417 um2, perimeter 3.24 um, and 0.57 fF of wiring capacitance on DIODE. The kit's
  Spectre models are a transistor subset, so SkyWater's `sky130_fd_pr__diode_pw2nd_05v5` model card was used, with
  SkyWater's per-corner junction multipliers.
- **Capacitance:** the charge an ideal 0 <-> VDD ramp delivers to DIODE, divided by VDD (the input-charge method of
  the other cells; the average over the full swing of the reverse-biased junction, wiring included): 1.32 fF at TT,
  1.43 fF at SS -40 C, 1.49 fF at SS 150 C, 1.18 fF at FF -40 C, 1.48 fF at SS 100 C. Rise and fall agree within
  0.1 %; the input slew changes the value by about 1 %.
- **Leakage:** at the DC operating point, VDD x the reverse junction current with DIODE at VDD (0 with DIODE at 0):
  3.6e-6 nW at TT, 0.57 nW at SS 150 C, 0.010 nW at SS 100 C, below 1e-8 nW at -40 C. cell_leakage_power is the mean
  of the two states. The values assume the junction is reverse biased (DIODE between 0 V and VDD).
- **Group:** area 3.1968 um2 (0.96 x 3.33 um), footprint `sky130_fd_sc_hs__diode`, the four pg_pins as every cell
  of the library, input pin DIODE (capacitance, rise / fall capacitance, max_transition 1), no timing arcs and no
  internal power (the cell has no supply connection). No dont_use attribute: Genus's don't-use list in
  `cadence/genus_fdsc.tcl` already excludes `*__diode*` from synthesis, and `cadence/innovus_fdsc.tcl` names it as
  NanoRoute's antenna cell. Genus warns that the cell has no output pin (LBR-9), as it does for any antenna cell.

### and2_2 re-drawn for pin access

**Why.** In B2.2's and2_2 the met1 wire that carries the internal NAND output to the inverter gates ran about
0.1 um from where a router lands on the pins A, B and X, and the pins were narrow li1 strips (0.17 um) with 17, 17
and 115 legal via positions against SkyWater's 544, 1,024 and 1,344. Innovus routed it cleanly; OpenROAD's detailed
router did not (met1 shorts and spacing violations at the and2_2 instances of a maf32 test, which the new cell
removes).

**What changed.** The internal wire was re-routed away from the pin landings and the li1 pins were grown into the free
space. Devices (8, same W/L and nets; the CDL is unchanged), size (2.40 x 3.33 um, 5 sites), pin names and pin layer
are as before. New views: cell GDS and its structure in the library GDS, LEF macro, OA layout view, extracted netlist
and the Liberty group in all eight Liberty files.

| Legal via positions | SkyWater and2_2 | B2.2 and2_2 | B2.3 and2_2 |
|---|---:|---:|---:|
| A | 544 | 17 | **774** |
| B | 1,024 | 17 | **1,272** |
| X | 1,344 | 115 | **1,584** |

(`python/pinaccess.py`: an mcon with a met1 landing at least 0.14 um from all other met1, on a 10 nm grid.)

**Checks** (kit 2026.11.27): Pegasus DRC in a tapped row 0 of 127, LVS MATCH at -40, 25 and 150 C, antenna 0 of 13;
LEF pin shapes equal the GDS pin shapes, li1 / mcon / met1 fully covered, antenna areas as B2.2's and equal to the
CDL; OA `strmin` without errors.

**Timing and power against B2.2's and2_2** (re-characterized by the method of the other cells; Liberty, mean over the
table entries):

| Corner | Delay mean (largest) | Largest delay change inside max_transition | Transition mean | A capacitance | B capacitance | Output-pin energy mean | Input-pin energy mean |
|---|---:|---:|---:|---:|---:|---:|---:|
| SS -40 C | +0.42 % (+1.54 %) | +3.8 ps | +0.26 % | +5.5 % | +2.7 % | +1.2 % | +2.6 % |
| SS 150 C | +0.44 % (+1.47 %) | +3.7 ps | +0.33 % | +5.6 % | +2.3 % | +1.5 % | +2.2 % |
| TT 25 C | +0.34 % (+1.52 %) | +1.8 ps | +0.11 % | +5.8 % | +2.6 % | +1.3 % | +2.0 % |
| FF -40 C | +0.22 % | -1.5 ps | +0.01 % | +5.8 % | +2.8 % | +0.6 % | +2.1 % |
| SS 100 C | +0.45 % (+1.47 %) | +4.7 ps | +0.35 % | +5.5 % | +2.5 % | - | - |

The larger li1 pins add input capacitance; the A arcs slow by about 1 %, the B arcs by about 0.6 %, the pull-up is
unchanged. At FF -40 C the largest relative changes (up to +10.8 %, a few picoseconds) are on the 1.5 ns input-slew
row beyond max_transition, where the calibration rule works on near-zero delays. Leakage is unchanged (-0.2 % at TT),
max_capacitance changes by at most 0.13 %, area is unchanged. Spectre at 60 ps and 5 / 20 fF: the worst delay is
0.3 to 0.5 % above B2.2's cell and 2.7 to 7.6 % below SkyWater's and2_2 at the four flow corners.

## sky130_faster B2 to B2.2 (2026.11.28 to 2026.11.29): the library

### The 34 cells

| Cell | Kind | Devices ours / stock | Width ours / stock um |
|---|---|---|---|
| inv_2 | hand-drawn | 4 / 4 | 1.44 / 1.44 |
| inv_4 | hand-drawn | 8 / 8 | 2.40 / 2.40 |
| nand2_1 | hand-drawn | 4 / 4 | 1.44 / 1.44 |
| nand2_2 | hand-drawn | 8 / 8 | 2.40 / 2.40 |
| nand2_8 | hand-drawn, 15 sites (stock 17) | 28 / 24 | 7.20 / 8.16 |
| nand3_2 | hand-drawn | 12 / 12 | 3.36 / 3.36 |
| nand4_2 | hand-drawn, 9 sites (stock 10) | 16 / 16 | 4.32 / 4.80 |
| and2_2 | hand-drawn (re-drawn in B2.3) | 8 / 8 | 2.40 / 2.40 |
| and2_4 | hand-drawn | 16 / 16 | 4.32 / 4.32 |
| xor2_2 | hand-drawn | 18 / 15 | 4.80 / 4.80 |
| xor2_4 | hand-drawn | 34 / 30 | 8.64 / 8.64 |
| dfxtp_2 | hand-drawn | 26 / 26 | 8.64 / 8.64 |
| dfxtp_4 | hand-drawn | 32 / 31 | 9.60 / 9.60 |
| xor2_1, xnor2_1, xnor2_2, mux2_1, mux2_2, mux2i_1, a21oi_1, a21oi_2, a22oi_1, a22oi_2, a222oi_1, a222oi_2, o21ai_1, o21ai_2, o22ai_1, o22ai_2 | SkyWater's layout and circuit, transistors resized | as stock | as stock |
| mux2i_2 | input inverters and a transmission-gate pair, gate-only inputs | 18 / 18 | 6.24 / 6.24 |
| mux2i_4 | input inverters and a transmission-gate pair, gate-only inputs | 36 / 35 | 10.08 / 10.08 |
| mux4_2 | transmission-gate tree with buffered inputs | 32 / 28 | 10.56 / 10.56 |
| nand2_12 | hand-drawn, **new cell**, 21 sites | 40 / - | 10.08 / - |
| nand2_16 | hand-drawn, **new cell**, 29 sites, don't-use in the shipped scripts | 56 / - | 13.92 / - |

Each replaced cell keeps the stock cell's name, pins, logic function and footprint (cell boundary, rails, n-well and
implant edges), so it abuts every library cell and needs no change in RTL or scripts. Every input of these cells
drives transistor gates only (read from the CDL: 32 of 32). The library has 392 cells: SkyWater's 390 and the two new
ones.

**Every view of a replaced cell was replaced**: the cell GDS (`gds/cells/`) and its structure in the merged library GDS,
the OpenAccess layout view (Virtuoso `strmin` of the GDS with the kit's layer map; symbol views kept), the CDL
subcircuit, the Spectre netlist written from the CDL, the conventional Quantus extraction at 150 C in
`spice/extracted/`, the LEF macro (Cadence Abstract Generator on the GDS, reformatted to the stock macro's layout,
VPB / VNB copied from the stock macro, antenna areas from the layout's own connectivity) and the Liberty groups in all
eight Liberty files. The Verilog models are unchanged (same functions). Area in the Liberty = width x 3.33 um2 where a
cell is narrower than stock (nand2_8 23.976, nand4_2 14.3856 um2) and for the new cells (nand2_12 33.5664, nand2_16
46.3536 um2).

**The new cells nand2_12 and nand2_16** have no SkyWater counterpart. Their names follow SkyWater's scheme; their
attributes, footprint and table grids are those of nand2_8, with the load axis divided by rho = drive of nand2_8 /
drive of the new cell (0.7 for nand2_12, 0.5 for nand2_16). Their timing is referenced to this library's nand2_8 at
equal electrical effort: T(k)(slew, C) = T(nand2_8)(slew, rho C) x Spectre(k)(slew, C) / Spectre(nand2_8)(slew, rho C),
with the blend rule below; pin capacitance = nand2_8's x the ratio of measured input charges; max_capacitance =
nand2_8's x the ratio of the loads at which the slowest output transition reaches 1 ns. The same method applied to
independent Spectre runs reproduces the tables within 0.7 %. **nand2_16 (13.92 um) is wider than the 12.52 um gap
between the well-tap columns of the shipped Innovus script** (`addWellTap -cellInterval 13`): Innovus cannot place
it, so it is on the don't-use lists of `cadence/genus_fdsc.tcl` and `cadence/innovus_fdsc.tcl`. With the 35 stock
cells that are wider than the gap, all 36 are don't-use in the shipped scripts (`README.md`, "Using the library").
nand2_12 places and routes cleanly.

### Extraction and timing characterization

- **Extraction.** Pegasus LVS with this kit's deck (must MATCH), then Quantus 25.1 with this kit's `qrcTechFile`,
  `cadence/qrc/layer_setup` and `tech_cmd`: `extract -type rc_coupled`, probabilistic field solver
  (`-field_solver_type probabilistic -use_field_solver high_accuracy -extract_via_cap true`), at the corner
  temperature (-40, 25, 100, 150 C). Re-extracting a released GDS reproduces the netlist the Liberty was
  characterized on (identical apart from the date in the header).
- **Measurement.** Spectre 25.1 with `spice/models/sky130_digital_{ss,tt,ff}.spice`: ideal PWL input ramps
  (20-80 % slew = index_1), delay at 50 %, transition 20-80 %, every grid point of the stock cell's own tables. A
  timing group with `when` is measured with the side inputs that `when` fixes; otherwise the worst over the
  sensitizing side-input states. Input capacitance = the charge the ideal source delivers over a whole input edge
  (Miller charge included) / VDD, rise and fall separately. Flip-flops: CLK->Q at 50 ps data slew; setup and hold by
  bisection (Q settles to the captured value with CLK->Q at most 10 % above its value at a generous offset; 2 ps
  resolution); minimum pulse widths the same way.
- **Each output edge from its DC state.** A Liberty table entry describes one edge from a settled state. A transient
  that applies both input edges in one run starts the second edge from wherever the first left the cell, which in
  multi-stage cells is not always settled (the output still moving, internal nodes not yet arrived, or floating nodes
  drifting for tens of nanoseconds). xor2_1, mux2i_1, mux2i_2, mux2i_4 and mux4_2 (and their stock references) were
  therefore characterized with each output edge in its own transient from the DC operating point; for them this moved
  calibrated values by up to 11.4 % (delay) and 15 % (transition). For the other cells the error cancels in the cell /
  stock ratio (same topology, similar sizes): their calibrated values agree with the DC-state Spectre runs within
  about 2 % (validation below).
- **Referenced to SkyWater's tables ("calibrated").** The same measurement of SkyWater's own layout of each cell
  (extracted the same way) is the reference. With m = the smaller of our stock delay and the shipped value and
  w = (m - 20 ps) / 20 ps limited to 0..1, a delay entry is w x shipped x cell / stock + (1 - w) x (shipped + cell -
  stock): the difference below 20 ps, the ratio above 40 ps, linear between (a ratio of two near-zero delays would
  otherwise multiply the shipped value by a meaningless factor). Two guards: an entry that would be negative although
  shipped, cell and stock are all positive takes the ratio, and an entry below its neighbour at the next smaller load
  is raised to it unless both are pure ratio, so every row rises with load. Transition tables: ratio (the smallest
  stock transition is 4.96 ps). Hold: shipped + (cell - stock). Setup, pin capacitance, min_pulse_width and
  max_capacitance: shipped x cell / stock. Calibrating SkyWater's own layouts against themselves returns the shipped
  tables exactly. Kept from stock: area (except as above), footprint, pg_pins, function, ff, clock, direction,
  max_transition, related power pins, power_down_function, timing_type / sense / when / sdf_cond, templates and grids.
  The SS 100 C file (not read by the flow) carries this flow's own, uncalibrated timing for the replaced cells.
- **Census of the delay entries**, read back from the Liberty files (every entry equals the rule recomputed from the
  shipped and characterized tables):

| Corner | Delay entries | Difference | Blend | Ratio | Ratio kept for the sign | Held for load order (largest) | Negative entries (in the shipped tables) |
|---|---:|---:|---:|---:|---:|---|---|
| SS -40 C | 110,916 | 15 | 495 | 110,406 | 0 | 0 | 0 (0) |
| SS 150 C | 56,758 | 7 | 216 | 56,535 | 0 | 0 | 0 (0) |
| TT 25 C | 143,780 | 420 | 1,405 | 141,945 | 3 | 7 (16.6 ps) | 129 (173) |
| FF -40 C | 156,156 | 4,063 | 3,577 | 148,375 | 45 | 96 (40.4 ps) | 2,068 (2,400) |

  The remaining negative entries are SkyWater's own negative delays at slow input edges. Where the weight changes
  between neighbouring grid points a table can step by more than its own slope: at the SS corners no such seam is
  visible (largest jump 5.5 ps against a natural step of 22.9 ps); at TT 15 seams inside max_transition exceed 5 ps
  and the natural step (largest 20.1 ps, nand2_8 B->Y fall at 0.67 to 1 ns input slew), at FF -40 C 20 (largest
  37.1 ps, nand4_2 at 1 ns input slew). All are on the input-slew rows of 0.67 ns and above.

### Timing validation against independent Spectre runs

Spectre (one thread per job) simulated sampled table points of every replaced cell and of its stock cell at the four
flow corners, on the characterization netlists, independently of the characterization: the 30 combinational cells
each output edge from the DC state, dfxtp_2 and dfxtp_4 rise then fall 14 ns or more apart. A point is flagged when it
differs by more than 2 % and more than 2 ps.

- **Calibrated delay** (the Liberty the flow reads, against the rule applied to Spectre(cell) and Spectre(stock)):
  **0 flagged of 16,887 points.**
- **Calibrated transition: 15 flagged of 16,888**, all at most 4.8 % and below 10 ps.
- **Uncalibrated tables** against Spectre: 1,345 delay and 548 transition points flagged; these are the second-edge
  deviations of the two-edge characterization of the cells not re-characterized from the DC state, which cancel in
  the calibrated ratio.
- **Flip-flop setup and hold** (pass / fail boundary located by Spectre): within 11.1 ps of the rule applied to the
  Spectre boundaries, 4 of 160 points above 4 ps.
- **New cells:** within 0.7 %, 0 flagged.
- **Not validated:** minimum pulse widths, the CCS data of `lib/ccs/`, the SS 100 C file.

Per cell (A: Spectre minus the cell's own uncalibrated table; B: calibrated Liberty minus the rule applied to Spectre;
C: this flow's stock cell against SkyWater's shipped table, mean delay difference; mean % / largest % / largest ps,
flagged of points):

| Cell | A delay | A transition | B calibrated delay | B calibrated transition | C stock vs shipped, delay mean %: SS -40 / SS 150 / TT / FF -40 |
|---|---|---|---|---|---|
| inv_2 | +0.22 / +1.7 % / 14.2 ps (0 of 72) | -0.53 / -3.8 % / 12.8 ps (1 of 72) | +0.02 / +1.6 % / 5.0 ps (0 of 72) | -0.06 / -2.5 % / 7.7 ps (1 of 72) | +22.5 / +14.9 / +15.0 / +10.1 |
| inv_4 | +0.30 / +4.8 % / 8.7 ps (1 of 72) | -0.62 / -6.5 % / 9.5 ps (3 of 72) | -0.02 / -0.9 % / 4.1 ps (0 of 72) | +0.01 / +1.6 % / 5.8 ps (0 of 72) | +18.1 / +23.4 / +8.3 / +5.9 |
| nand2_1 | +0.11 / +1.1 % / 15.0 ps (0 of 144) | -0.45 / -2.3 % / 10.6 ps (1 of 144) | +0.00 / +0.4 % / 3.4 ps (0 of 144) | +0.00 / +0.9 % / 6.0 ps (0 of 144) | +19.5 / +34.4 / +16.4 / +10.1 |
| nand2_2 | +0.06 / +0.7 % / 8.1 ps (0 of 144) | -0.35 / -1.2 % / 11.4 ps (0 of 144) | +0.08 / +1.5 % / 8.7 ps (0 of 144) | -0.07 / -2.1 % / 8.5 ps (1 of 144) | +18.1 / +22.9 / +11.2 / +7.0 |
| nand3_2 | +0.07 / +0.9 % / 12.7 ps (0 of 216) | -0.32 / -1.4 % / 8.5 ps (0 of 216) | +0.01 / +1.4 % / 8.4 ps (0 of 216) | -0.00 / -1.9 % / 7.1 ps (0 of 216) | +17.1 / +21.4 / +8.9 / +10.0 |
| and2_2 (B2.2 layout) | +0.04 / -1.0 % / 3.9 ps (0 of 144) | -0.40 / -5.2 % / 7.1 ps (1 of 144) | +0.00 / +0.5 % / 2.9 ps (0 of 144) | +0.09 / +4.5 % / 3.3 ps (0 of 144) | +22.0 / +21.4 / +20.9 / +15.6 |
| and2_4 | +0.06 / +0.7 % / 4.7 ps (0 of 144) | -0.42 / -5.3 % / 6.9 ps (1 of 144) | -0.01 / -0.7 % / 2.3 ps (0 of 144) | +0.06 / +4.8 % / 4.5 ps (1 of 144) | +23.7 / +23.7 / +24.1 / +27.0 |
| xor2_2 | +0.91 / +12.3 % / 30.1 ps (37 of 288) | -0.53 / -9.3 % / 16.0 ps (10 of 288) | -0.14 / -1.9 % / 5.2 ps (0 of 288) | +0.01 / +2.1 % / 7.5 ps (0 of 288) | +19.6 / +21.1 / +15.3 / +12.8 |
| xor2_4 | +0.89 / +10.9 % / 27.0 ps (37 of 288) | -0.52 / -8.2 % / 14.9 ps (8 of 288) | -0.13 / -1.8 % / 4.3 ps (0 of 287) | +0.14 / +2.4 % / 3.2 ps (0 of 288) | +17.9 / +19.5 / +17.2 / +14.3 |
| dfxtp_2 | +0.02 / +0.7 % / 5.2 ps (0 of 72) | -0.22 / -0.8 % / 12.0 ps (0 of 72) | +0.00 / +0.5 % / 2.9 ps (0 of 72) | +0.01 / +0.2 % / 6.2 ps (0 of 72) | +26.3 / +21.0 / +19.0 / +23.8 |
| dfxtp_4 | -0.00 / +0.4 % / 3.3 ps (0 of 72) | -0.19 / -0.6 % / 5.6 ps (0 of 72) | +0.01 / -0.2 % / 1.6 ps (0 of 72) | +0.01 / +0.3 % / 2.8 ps (0 of 72) | +24.3 / +20.2 / +20.4 / +23.3 |
| nand2_8 | +0.08 / +1.0 % / 5.9 ps (0 of 144) | -0.37 / -1.7 % / 9.1 ps (0 of 144) | +0.04 / +1.2 % / 8.6 ps (0 of 144) | +0.05 / -1.0 % / 6.8 ps (0 of 144) | +22.3 / +25.8 / +11.9 / +8.5 |
| nand4_2 | +0.10 / +2.0 % / 16.8 ps (0 of 288) | -0.36 / -2.8 % / 13.3 ps (2 of 288) | -0.02 / -1.3 % / 10.0 ps (0 of 288) | +0.05 / -1.9 % / 9.3 ps (0 of 288) | +16.7 / +25.0 / +20.9 / +11.0 |
| xor2_1 | +0.05 / -4.4 % / 7.4 ps (1 of 288) | -0.35 / -2.9 % / 7.5 ps (2 of 288) | +0.01 / +2.9 % / 3.6 ps (0 of 288) | -0.02 / +1.3 % / 5.2 ps (0 of 288) | +22.2 / +23.5 / +18.3 / +13.4 |
| xnor2_1 | +0.30 / +3.9 % / 15.3 ps (14 of 288) | -0.50 / -8.4 % / 8.2 ps (6 of 288) | -0.02 / -0.8 % / 4.0 ps (0 of 288) | +0.03 / +2.0 % / 4.1 ps (0 of 288) | +14.3 / +18.0 / +13.2 / +10.6 |
| xnor2_2 | +0.40 / +5.2 % / 17.3 ps (23 of 288) | -0.51 / -9.0 % / 7.8 ps (12 of 288) | -0.02 / -0.4 % / 3.0 ps (0 of 288) | +0.01 / +0.8 % / 3.8 ps (0 of 288) | +10.3 / +16.7 / +9.2 / +5.7 |
| mux2_1 | +0.33 / +3.8 % / 19.3 ps (11 of 432) | -0.20 / -4.0 % / 8.6 ps (6 of 432) | -0.05 / +0.9 % / 8.0 ps (0 of 432) | +0.01 / +4.2 % / 3.4 ps (1 of 432) | +25.5 / +21.3 / +18.0 / +11.6 |
| mux2_2 | +0.28 / +2.8 % / 12.6 ps (5 of 432) | -0.15 / +2.8 % / 8.2 ps (4 of 432) | -0.02 / -0.7 % / 2.7 ps (0 of 432) | -0.01 / -1.1 % / 4.8 ps (0 of 432) | +27.3 / +24.8 / +22.7 / +18.3 |
| a21oi_1 | +0.64 / +10.6 % / 26.3 ps (26 of 360) | -0.60 / -8.3 % / 15.5 ps (16 of 360) | -0.07 / -1.7 % / 15.5 ps (0 of 360) | +0.03 / +2.2 % / 6.7 ps (1 of 360) | +14.4 / +20.2 / +11.3 / +6.0 |
| a21oi_2 | +0.67 / +12.6 % / 31.2 ps (29 of 360) | -0.55 / -9.5 % / 17.4 ps (9 of 360) | -0.07 / -1.1 % / 17.4 ps (0 of 360) | +0.03 / +1.1 % / 4.4 ps (0 of 360) | +13.8 / +21.4 / +12.6 / +8.8 |
| a22oi_1 | +0.84 / +15.5 % / 35.4 ps (96 of 864) | -0.55 / -9.9 % / 20.4 ps (38 of 864) | -0.07 / -1.3 % / 11.6 ps (0 of 864) | +0.05 / +1.8 % / 9.5 ps (0 of 864) | +17.7 / +20.9 / +15.2 / +10.8 |
| a22oi_2 | +0.79 / +13.3 % / 31.4 ps (100 of 864) | -0.50 / -8.1 % / 17.7 ps (29 of 864) | -0.07 / +2.0 % / 12.6 ps (0 of 864) | +0.04 / +1.2 % / 9.7 ps (0 of 864) | +17.6 / +21.4 / +15.0 / +14.5 |
| a222oi_1 | +1.49 / +21.6 % / 74.4 ps (424 of 2160) | -0.52 / -8.1 % / 24.7 ps (103 of 2160) | -0.14 / -1.7 % / 8.2 ps (0 of 2160) | +0.04 / +2.1 % / 8.6 ps (3 of 2160) | +23.5 / +25.6 / +23.3 / +13.0 |
| a222oi_2 | +1.54 / +22.7 % / 79.6 ps (428 of 2160) | -0.48 / -8.3 % / 24.9 ps (100 of 2160) | -0.15 / -1.7 % / 8.6 ps (0 of 2160) | +0.03 / +2.0 % / 6.7 ps (3 of 2160) | +21.7 / +25.0 / +19.1 / +12.5 |
| o21ai_1 | +0.26 / +3.8 % / 24.2 ps (4 of 360) | -0.30 / +8.3 % / 11.5 ps (13 of 360) | -0.02 / -0.7 % / 2.6 ps (0 of 360) | -0.01 / -0.8 % / 3.5 ps (0 of 360) | +13.1 / +19.1 / +9.4 / +6.8 |
| o21ai_2 | +0.34 / +4.9 % / 11.8 ps (9 of 360) | -0.27 / +9.1 % / 14.4 ps (22 of 360) | -0.03 / -1.2 % / 6.0 ps (0 of 360) | +0.02 / +1.8 % / 5.2 ps (0 of 360) | +17.7 / +23.3 / +9.1 / +8.7 |
| o22ai_1 | +0.38 / +5.1 % / 24.5 ps (37 of 864) | -0.11 / +9.6 % / 17.2 ps (62 of 864) | -0.04 / +1.5 % / 8.2 ps (0 of 864) | -0.01 / -2.2 % / 7.6 ps (1 of 864) | +15.8 / +19.8 / +13.5 / +10.5 |
| o22ai_2 | +0.51 / +7.7 % / 17.3 ps (61 of 864) | +0.09 / +14.7 % / 22.9 ps (78 of 864) | -0.04 / -0.9 % / 7.8 ps (0 of 864) | -0.01 / +1.3 % / 4.1 ps (0 of 864) | +23.1 / +26.2 / +19.5 / +17.7 |
| mux2i_1 | +0.14 / +3.8 % / 7.2 ps (2 of 432) | -0.33 / -3.3 % / 9.8 ps (8 of 432) | -0.01 / -1.2 % / 4.2 ps (0 of 432) | +0.01 / +1.6 % / 6.9 ps (0 of 432) | +27.2 / +28.7 / +20.5 / +17.2 |
| mux4_2 | +0.03 / -1.2 % / 3.0 ps (0 of 2560) | -0.30 / -1.4 % / 4.8 ps (0 of 2560) | -0.05 / +1.5 % / 5.6 ps (0 of 2560) | -0.01 / -1.5 % / 3.5 ps (0 of 2560) | +24.1 / +23.8 / +22.6 / +15.5 |
| mux2i_2 | +0.16 / +2.1 % / 7.5 ps (0 of 432) | -0.29 / -2.9 % / 9.1 ps (8 of 432) | -0.04 / -1.2 % / 5.5 ps (0 of 432) | +0.00 / +2.2 % / 6.0 ps (1 of 432) | +14.3 / +16.5 / +14.4 / +9.9 |

Column C shows why the tables are referenced to SkyWater's: this flow's measurement of SkyWater's own layouts is 6 to
34 % slower than SkyWater's shipped tables (the open transistor models are not the foundry models behind those
tables). The replaced cells are therefore carried as the difference from their stock cells, not as absolute numbers.

### Checks on every replaced cell

| View | Check | Result |
|---|---|---|
| `gds/cells/<cell>.gds`, library GDS | XOR per layer against the source layout; labels; the other structures against stock | 0 um2 on every layer, all 32; the other 358 structures equal stock |
| OA layout views | `strmout` of the whole OA library, XOR against the GDS | equal on every layer of the kit's layer map (all 390 views at the time of the check) |
| CDL | Pegasus LVS of the release GDS against the release CDL subcircuit | 32 MATCH |
| LEF | Abstract Generator on the release GDS, macro text compared | 32 of 32 identical; SIZE = cell boundary, pin shapes = GDS pin shapes, li1 / mcon / met1 fully covered, ANTENNAGATEAREA = CDL gate area |
| `spice/netlists`, `spice/extracted` | regenerated from the release CDL; fresh Pegasus LVS and conventional 150 C extraction of the release GDS | identical, 32 of 32 |
| Liberty | every table's netlist receipt names the release GDS, the kit files, the field-solver settings and the corner temperature | 32 of 32 current |
| Cadence cell checks | Pegasus DRC in a tapped row, LVS at -40, 25 and 150 C, antenna deck | 0 of 127, MATCH x 3, 0 of 13 |
| Abutment | every replaced cell against every library cell, 13 layers | 0 conflicts |
| Routing | Innovus 20.16 blocks of every combinational type (10 each, with 48 flip-flops, 60 % utilization) and of 14 types (24 each, 70 %) and with nand2_12 | Innovus verify_drc 0, connectivity clean, Pegasus 0 of 127, LVS MATCH |
| Liberty against the Cadence cell runs | the same measurement at exactly 60 ps and 5 / 20 fF | reproduces each run (0.0 %); interpolated tables within 2.9 % |

The OA layout views lack SkyWater's cell-outline box on stream layer 236/0 (the kit's layer map has no entry for it),
for stock and replaced cells alike.

### What to know about individual cells

- **mux2i_2 and mux2i_4 are a different circuit from SkyWater's** (input inverters and a transmission-gate pair,
  gate-only inputs). Their slowest arc is 41 to 47 % faster than stock, but their data-to-output fall arcs are slower
  than stock (up to +49.8 % and +39.2 % at 60 ps and 5 / 20 fF), their input charge is up to 1.20 and 1.29 times
  stock's, and they have fewer legal via positions on S and Y (294 and 126 / 178). Driven through an extracted stock
  inv_1 instead of an ideal source, their arcs slow by 6.6 to 7.5 % (mux2i_2) and 3.3 to 8.9 % (mux2i_4) on average
  per input, the stock cells by 5.1 to 5.6 % and 3.8 to 7.0 %. No input draws static current.
- **mux4_2** is a transmission-gate tree behind input inverters; its X-rise arcs are up to 17 % slower than stock while
  its slowest arc is 29 % faster, and it draws 2 to 4 times the stock static supply current.
- **nand2_8 (15 sites) and nand4_2 (9 sites)** are narrower than stock (17 and 10 sites); the Liberty area follows the
  width. nand2_8: the A->Y and B->Y fall arcs are up to 38.7 % slower than stock at 60 ps and 5 / 20 fF, while the
  slowest arc is 22 to 43 % faster. nand4_2: pin D has one legal via position on the routing grid.
- **inv_4**: 5.6 to 8.0 % faster on its slowest arc, the fall arcs up to 5.4 % slower than stock; pin A has 731 legal
  via positions against stock's 4,077.
- **and2_4**: its output strap is drawn on the met1 pin purpose, so the LEF pin X includes it and the router may land
  on it.
- **xor2_1** (resized) has a weaker pull-down than stock: faster at 5 to 20 fF, slower at heavy loads.
- **xnor2_2 pin A** has own-net met1 outside the pin shape, exactly as SkyWater's cell.
- **Flip-flops dfxtp_2 / dfxtp_4:** hold times larger than stock (62 to 69 ps larger at 60 ps data and clock slew,
  still negative); D takes 1.4 to 1.65 times the stock input charge, CLK 0.8 times; min_pulse_width_low larger than
  shipped (0.396 against 0.304 ns for dfxtp_2 at SS -40 C; SkyWater's cell measured the same way gives 0.383 ns).
- **Pin access:** several pins have few legal via positions (D and CLK of the flip-flops 17 each; A and B of and2_2
  and A of and2_4 17 in B2.2; D of nand4_2 one). They routed without violations in the test blocks and in maf32.
- **Electromigration and contact redundancy** were not assessed; several junctions carry one contact where stock has
  two or three.

### Power before B2.3 (B2.1, B2.2; superseded)

B2 had no power data for the 34 cells. B2.1 added it as SkyWater's shipped value x (our cell / our measurement of the
stock cell), the calibration rule of the timing; B2.2 re-measured the flip-flop leakage with a longer settling time.
B2.3 replaces both with absolute measurements (above). The "own Liberty" power of this library in B2.3's maf32 trials
([details.md](details.md#b23s-maf32-trials-history)) is B2.2's.

## 2026.11.27: process file corrected to the foundry's typical corner (base kit)

`cadence/qrc/sky130.ict` comes from Oklahoma State's sky130_cds. Every conductor and via entry in it
was compared with SkyWater's own parasitic models in sky130_fd_pr
(`models/r+c/res_typical__cap_typical.spice` and `models/sky130_fd_pr__model__r+c.model.spice`,
at the commit in `VERSION`), and the layer stack with SkyWater's process stack diagram. Six
resistance entries differed. They now carry the foundry's values and temperature coefficients
(reference temperature 30 C, as before).

| Entry | Before | Now | Foundry parameters |
|---|---|---|---|
| Contact, li1 to N+ diffusion | 15 ohm, no temperature law | 182 ohm, tc1 2.254e-4, tc2 -1.038e-6 | `rcn`, `tc1rcn`, `tc2rcn` |
| Contact, li1 to P+ diffusion | 15 ohm, no temperature law | 600 ohm, tc1 5.250e-4, tc2 3.544e-6 | `rcp`, `tc1rcp`, `tc2rcp` |
| N+ diffusion sheet | 15 ohm/sq, no temperature law | 120 ohm/sq, tc1 1.422e-3, tc2 6.569e-7 | `rdn`, `tc1rsn`, `tc2rsn` |
| P+ diffusion sheet | 15 ohm/sq, no temperature law | 197 ohm/sq, tc1 1.259e-3, tc2 2.204e-6 | `rdp`, `tc1rsp`, `tc2rsp` |
| li1 sheet | 12.8 ohm/sq | 12.2 ohm/sq | `rl1` |
| Contact, li1 to poly | 152 ohm | 145.28 ohm | `rcp1` |

The contact to diffusion is the one that matters. SkyWater's extraction rules extract these
contacts on every FET and leave them out of the transistor model, so 15 ohm understated the
resistance in series with every source and drain by a factor of 12 on N+ and 40 on P+. The
15 ohm and the 15 ohm/sq read as placeholders: they carried no temperature coefficients,
unlike every other entry in the file.

The li1 sheet and the poly contact are a choice between foundry sources that differ by under
5 %. SkyWater's public extraction-rules table and the open PDK's Magic deck have 12.8 ohm/sq
and 152 ohm. The model library has 12.2 ohm/sq and 145.28 ohm. The model library was taken
because this release's transistor models come from it, every other resistance, width bias and
temperature coefficient in the ICT agrees with it to the last digit, and the public table also
lists 15 ohm for "LICON" and 152 ohm for "MCON", which no model or deck supports.

Unchanged, because it already agreed with the foundry: the poly and metal sheet resistances,
every width bias, every other temperature coefficient, mcon and via to via4, all layer
heights and thicknesses, and the dielectric constants up to PI1. PI2 and MOLD are not in the
foundry's diagram and were not checked. `cadence/qrc/tech_cmd` is unchanged.
`docs/patches/ict-foundry-values.patch` is the whole diff of the ICT. The compiled file was written
by Techgen 24.1 (Quantus 25.1) with `Techgen -update_process`, from the upstream compiled file
and the corrected ICT.

### What changes in extraction

- **Capacitance models: unchanged.** `cadence/qrc/qrcTechFile` was updated with `Techgen -update_process`,
  which rewrites the resistance data and leaves the capacitance models as Oklahoma State
  compiled them.
- **Resistance: every extracted netlist is new.** All 390 cells in `spice/extracted/` were
  extracted again with the corrected process, at 150 C, after LVS matched on each one with the
  new deck. Output resistance, from an output pin to the source and drain terminals, goes from
  a median 9.4 ohm to 82 ohm, 2 to 22 times its old value (5th to 95th percentile). Gate
  resistance falls by a median 2 %, from the li1 sheet and the poly contact. 17,688 of the
  28,863 resistors changed value; none was added or removed except in `diode_2` (below).
- **Capacitance in the netlists: identical in 388 cells.** Two shipped netlists were stale and
  are now extracted from what the release ships. `diode_2` had no antenna diode: it was
  extracted before the LVS deck recognized `diode_pw2nd`, which now appears behind its
  contacts. `xor3_1` was extracted from the layout before its metal-1 fix (`docs/patches/cell-fixes.txt`);
  its total capacitance is 0.17 % higher now. Extracted with the old and the new process on the
  same layout and deck, both cells have identical capacitance.
- **Timing.** With the release models in ngspice at SS, 1.60 V, 150 C, 60 ps input slew, 5 and
  20 fF loads and a 1 kohm source, the worst delay of ten cells (`inv_1`, `inv_4`, `nand2_2`,
  `nand3_1`, `and2_4`, `a21oi_1`, `nor4_1`, `xor2_1`, `maj3_1`, `dfxtp_1`) rises by 1.4 % to
  10.1 %, median 4.4 %, against the shipped netlists. The largest change is the rising output
  of `xor2_1` at 20 fF, 11 % slower.
- **Characterization from the extracted netlists** (kit release 2026.11.27,
  Spectre at SS 150 C): mean delay against the shipped Liberty tables moves from +23.5 % and
  -9.4 % to +28.2 % and -7.4 % on `inv_1` (rise and fall), from +11.4 % and +3.2 % to
  +16.4 % and +10.1 % on `mux2_1` A0 to X, and from +7.4 % and +5.1 % to +13.2 % and +9.9 %
  on `dfxtp_1` CLK to Q. Input capacitance is unchanged, and setup and hold stay within 0.04 to
  0.14 ns of the tables. The shipped tables come from SkyWater's own flow, and the open
  transistor models already read slow on rising outputs, so this comparison cannot confirm or
  refute the contact value.
- **Place and route** (`cadence/examples/smoke/`): Innovus 20.16 reads the new `qrcTechFile`. The routed
  example's post-route timing is identical to the last digit, because its routes use metal 1
  and above, which did not change. DRC is clean and LVS matches.
- **The N+ and P+ contacts are extracted separately.** `cadence/pegasus/sky130_lvs.pvl` now derives
  `licon1_p` (contacts under the P+ implant) and `licon1_n` (the rest), and
  `cadence/qrc/layer_setup` gives each its resistance. All 390 cells and the example design match
  in LVS with it.

### What Quantus cannot follow

- It maps one diffusion layer for this ICT, so N+ and P+ diffusion share `N_SOURCE_DRAIN`, and
  it extracts no resistance inside diffusion. The diffusion sheet values are therefore a
  record of the process, not an input to extraction.
- Both diffusion contacts are named `CONT` in the ICT, as upstream has them, because
  `Techgen -update_process` refuses a renamed layer and a full recompilation would replace the
  capacitance models. Quantus resolves the name to the first entry, the P+ one, so
  `cadence/qrc/layer_setup` states both resistances with `res=`. A layer setup of your own that
  maps `CONT` without `res=` gets 600 ohm on every diffusion contact.
- It applies one temperature law, the P+ contact's, to both. From -40 C to 30 C the two laws
  agree within 0.5 %. At 100 C the N+ contact is extracted 4 % high, and at 150 C it is
  extracted at 203 ohm where the ICT gives 184 ohm, 10 % high.

### Compatibility

- `cadence/qrc/sky130.ict`, `cadence/qrc/qrcTechFile`, `cadence/pegasus/sky130_lvs.pvl` and `cadence/qrc/layer_setup`
  have new checksums against release 2026.11.18. Anything that pins the old ones must be re-pinned.
- **Use `cadence/qrc/layer_setup` from the same release as `cadence/pegasus/sky130_lvs.pvl`.** The deck
  names the diffusion contacts `licon1_n` and `licon1_p`. A layer setup written for an earlier
  release (`pro_cont=CONT ext_cont=licon1`) maps none of them. Quantus then only warns
  (`TECHGEN-41474`, `TECHGEN-41809`) and extracts those contacts as neither resistors nor
  conductors: an extraction made that way read 0.24 ohm for the output of `a21oi_1`, and the
  field-solver capacitance of `mux4_2` fell from 17.08 to 13.60 fF.

### Not regenerated

These do not depend on the process file and are as in kit release 2026.11.18: the DRC and
antenna decks and their tests, Liberty, LEF and GDS.

### Also corrected

- The kit's README said there is no public process-variation data for
  this stack. SkyWater's models publish resistance and capacitance corners
  (`models/r+c/res_{high,low}__cap_{high,low}.spice`). This release still ships the nominal
  corner only: QRC corners from those files need a full Techgen characterization of the
  capacitance side, which has not been run.
