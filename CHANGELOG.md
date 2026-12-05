# Changelog

Full notes, with every measured value: [docs/release_notes.md](docs/release_notes.md).

## 2026.12.05-B2.6

- **Spectre-referenced Liberty.** Every measured value of `lib/` (timing, setup / hold, minimum pulse width,
  `max_capacitance`, pin capacitance, internal power, leakage) is now an absolute Spectre 25.1 measurement on Quantus
  field-solver extractions of the cells as drawn, at all five corners (SS 100 C included); nothing is scaled to
  SkyWater's shipped tables. 306 of the 379 cells per file: the 34 cells of this project, 255 of SkyWater's cells from
  the stock Spectre library (the 253 of B2.3's power data and the enable flip-flops edfxtp_1 / edfxbp_1),
  16 don't-use cells characterized for this release (clkdlyinv3sd1-3_1, clkdlyinv5sd1-3_1, dlymetal6s2s / 4s / 6s_1,
  fah_1 / 2 / 4, fahcin_1, fahcon_1, decap_4 / 8) and diode_2. The other 73 don't-use cells keep SkyWater's data and are
  listed in each file's header. Structure (functions, `when`, templates, grids, areas) is unchanged. Each cell group
  says where its values come from; `lib/provenance_<corner>.json` gives every input file's sha256.
- **What changed in the timing reference:** up to B2.5 SkyWater's cells carried SkyWater's shipped timing, and this
  project's cells shipped x (our cell / SkyWater's cell). SkyWater's tables are faster than simulation of the drawn
  layouts (about 1.2 times overall, 1.3 to 1.4 times at light load), and on two routed maf32 paths simulated with
  Spectre, Innovus with the B2.5 Liberty was 29 to 32 % fast. **Every period quoted for B2.0 to B2.5 (and for stock
  with SkyWater's Liberty) is about 30 % optimistic**; the earlier relative comparisons used the same reference on
  both sides. Details: [docs/details.md](docs/details.md#what-changed-in-the-timing-reference-b26).
- **Input pin capacitance: settle window** (input charge until the cell has settled, Miller charge included), in
  `lib/`, `lib/stock_spectre/` and `lib/open/`.
- **Against B2.5's `lib/`** (per corner, median over cells of each cell's median ratio): delay at loads below 5 fF
  1.31 to 1.37, 5 to 20 fF 1.16 to 1.26, above 20 fF 1.08 to 1.17; transition 1.07 to 1.18; pin capacitance 1.28 to
  1.30 (TT, SS -40 C, SS 150 C, FF -40 C). This project's cells and SkyWater's change alike; the 73 kept cells are
  unchanged. At SS 100 C the 34 cells' timing is unchanged (B2.5 already carried their uncalibrated measurement there)
  and their power is new.
- **New: `lib/stock_spectre/`**, SkyWater's cells at Spectre values (376 cells, five corners; 287 characterized, 89
  don't-use cells with SkyWater's data), the reference of every comparison in the README. Values as delivered by its
  build; only the per-cell comments are reworded.
- **Removed: `lib/ccs/`** (SkyWater's CCS-noise data, which no longer matched the NLDM tables).
- **Per-cell deltas** (README cell table, Cell layouts, `docs/cell_specs.md`) now compare our cell in `lib/` with the
  stock cell in `lib/stock_spectre/`, both Spectre with settle-window pin capacitance (B2.5: against SkyWater's
  shipped Liberty).Most deltas move by less than a point; the
  sign changes for xnor2_2's slowest arc at TT (B2.5 -1.8 %, now +2.4 %) and two near-zero values (xnor2_2 mean delay
  at SS -40 C +0.1 -> -0.6 %, mux2_2 A0 capacitance 0.0 -> -0.3 %).
- **`lib/open/`** (library names `_solfeda_B26`): input pin capacitance re-written with the settle window from the
  same per-cell records (2,805 values per corner); every other value is B2.5's. It now agrees with `lib/` within about
  2 % (delay 0.977 to 0.987, pin capacitance 0.994 to 0.995, median per corner).
- **maf32 restated with Spectre Liberty on both sides** (README "Results"; B2.5's trials move to `docs/details.md` as
  history): one synthesis per library at 7.0 ns, the same recipe, CTS maximum transition 0.26 ns (0.21 is below what
  CCOpt reaches with settle-window pin capacitance). At 7.0 ns: all 4 trials of this library clean, best 6.463 ns,
  against 2 of 5 stock trials, best 6.898 ns (-6.3 %; mean -6.5 %). Tightest clean target: 6.6 ns against 6.8 ns.
  Cell area +8.8 %, power and energy per cycle at TT +40 %. Re-timed with the open Liberty, the same databases give
  0.986 to 1.008 times the period.
- **CI:** the Liberty digest reference moves from B2.2 to B2.6 (`tests/data/liberty_digest_B2.6.json`), the
  five `lib/` files only; a new check requires a Spectre note in every cell group except the cells the header lists as
  SkyWater's data, and that no input pin repeats a capacitance attribute.

## 2026.12.02-B2.5

- **Seventeen cells re-drawn with simpler layouts:** inv_2, nand2_1, nand2_2, nand2_8, nand3_2, nand4_2, and2_2, and2_4,
  xor2_2, xor2_4, mux2i_2, mux2i_4, mux4_2, dfxtp_2, dfxtp_4, nand2_12 and nand2_16 (of the hand-drawn cells only
  inv_4 is unchanged). Same transistors, pins, pin layers and footprints: the CDL, `spice/netlists/` and the Verilog are
  unchanged. Two contacts instead of three on p-row junctions between two gates; poly plates instead of thin bars;
  plain li1 strips instead of landing pads that gave off-grid positions only; flush contact pads; inputs on the routing
  grid (nand2_2, mux2i_2, mux2i_4, mux4_2); a second ground contact (nand2_2); plates and plain met1 legs in the
  flip-flops. A re-draw was adopted if it was simpler and faster in context (inv_2, nand2_1, nand3_2, nand4_2, and2_2,
  and2_4, xor2_2; dfxtp_4 by the user's decision), or, as a cleanup, at most 0.3 % slower at any corner with pin
  landings and DRC margin kept (the other nine, and a second pass of and2_2, and2_4, xor2_2 and dfxtp_4).
- **Speed against B2.4** (Spectre on Quantus field-solver extractions, 60 ps, 5 / 20 fF, largest delay over every arc,
  per corner): nand3_2, nand4_2, and2_2, and2_4 and xor2_2 0.35 to 2.0 % faster; inv_2, nand2_1, xor2_4, nand2_12 and
  nand2_16 0.03 to 0.18 % faster; dfxtp_4 0.07 to 0.32 % faster; nand2_2 0 to 0.67 % faster; mux2i_2 and mux4_2 within
  0.02 %; the cleanups nand2_8 and mux2i_4 +0.02 to +0.05 %, dfxtp_2 +0.07 to +0.13 %.
- **Liberty against B2.4:** delay means -1.3 to +0.08 % per corner; input capacitance -2.5 to +0.8 % (nand3_2,
  nand4_2, and2_2, and2_4 and xor2_2 B -1.5 to -2.5 %; nand2_2 A / B +0.4 / +0.8 %). With fewer contacts the
  largest table entry (slowest input, largest load) is up to +0.6 % at TT and +1.3 % at FF -40 C (and2_2, and2_4); at
  5 and 20 fF these cells are faster. Flip-flop setup and hold: 22 of 4,000 entries change by more than 3 ps, all at a
  clock or data slew of 0.75 ns or more (largest: hold -11.7 ps).
- **and2_2 leakage corrected:** B2.3 measured its re-drawn and2_2 with Spectre's default gmin (1e-12 S) instead of the
  1e-18 S of every other cell. B2.5 measures it like the others: -10 % at TT, 0.0176 -> 0.00038 nW at SS -40 C.
- **Pin access:** every li1 signal pin still has at least 126 legal via positions (mux2i_2 Y). Landing pads that
  gave off-grid positions only were removed in inv_2 (Y 707 -> 204) and and2_2 (X 1,584 -> 160); every pin keeps its
  on-grid landings. Inputs moved onto the routing grid gained: nand2_2 A 644 -> 1,260, mux2i_2 / mux2i_4 S 294 ->
  987 / 1,086, mux4_2 S0 1,476 -> 1,804.
- **Checks:** Pegasus DRC 0 of 127 in a tapped row, LVS MATCH and antenna 0 for every re-drawn cell; LEF pins equal to
  the GDS. Every generator in `python/` reproduces its released GDS, and the B2.4 options of the seventeen give the
  B2.4 cells.
- **Open Liberty** (`lib/open/`, library names `_solfeda_B25`): the 17 cells re-characterized by the same SolfEDA
  method at the four corners; the other 259 groups are byte-identical to B2.4's files. Open B2.5 against open B2.4:
  delay means -1.3 to +0.07 %, pin capacitance -1.6 to +1.0 %, the same pattern as `lib/`.
- Every other cell is unchanged (`tests/check_release.py digest`).
- **maf32 re-run with B2.5** (README "Results"; B2.4's trials move to `docs/details.md` as history): a new Genus
  synthesis at 4.9 ns and six Innovus trials, 5 of 6 clean (B2.4: 2 of 6), best 4.840 ns (B2.4: 4.837 ns), mean
  4.872 ns (B2.4: 4.902 ns). Against stock: best -9.7 %, mean -11.0 %. Cell area and physical energy per cycle are
  15 % lower than in B2.4's trials, but each library has one synthesis and the two are within 1 % in area; the
  difference arises in Innovus's optimization after synthesis (B2.4's design grew by about 22 %, B2.5's by about 5 %),
  not in the cells, which differ from B2.4's by 0 to 2 % in delay.

## 2026.12.01-B2.4

- **Seven cells re-drawn for router pin access:** and2_4, dfxtp_2, dfxtp_4, mux4_2, nand2_2, nand4_2 and xor2_4, the
  cells with a signal pin on li1 under 100 legal via positions. Same transistors and pins; li1 near the pins changed
  (and, in the flip-flops, one internal clock connection, now a short met1 strap). Legal via positions, B2.3 -> B2.4
  (SkyWater's cell in brackets):
  - and2_4 A 17 -> 693 (289);
  - dfxtp_2 CLK 17 -> 442 (704), D 17 -> 612 (753); dfxtp_4 CLK 17 -> 442 (704), D 17 -> 612 (1,310);
  - mux4_2 A0 48 -> 816 (357), A1 48 -> 576 (306), A2 48 -> 816 (1,188), A3 48 -> 720 (306), S0 20 -> 1,476 (3,650);
  - nand2_2 A 92 -> 644 (459), B 59 -> 1,013 (1,485);
  - nand4_2 D 1 -> 232 (2,160);
  - xor2_4 A 88 -> 617 (5,154).

  Every li1 signal pin of the 34 cells now has at least 126 positions.
- **nand4_2 faster than SkyWater's at every arc:** its slowest arc (D to Y rising) was 2 to 5 % slower than SkyWater's
  at the SS corners in B2.3. B2.4 draws it on SkyWater's 10 sites (B2.3: 9; Liberty area 14.3856 -> 15.984 um2, as
  SkyWater's), with two contact columns in the supply junction of the two D PMOS: slowest arc -4.5 % against
  SkyWater's at SS -40 C (B2.3: +2.0 %), -15.7 % to -27.2 % at the other corners (Spectre, 60 ps, 5 / 20 fF).
- **Speed against B2.3** (Spectre, worst delay over every arc, per corner): every re-drawn cell within
  +0.26 % at every corner (largest: mux4_2 at SS -40 C); flip-flops CLK to Q +0.06 to +0.23 %, setup and hold within
  one 1.2 ps step of the search; nand4_2 -6.2 % to -8.3 % (+0.1 % at SS 150 C, where its slowest arc is a fall).
- **Input capacitance against B2.3** (Liberty, TT): at most +2.6 % (and2_4 A); mux4_2 A0 to A3 +0.7 to +1.8 %,
  S0 +1.5 %; dfxtp_2 and dfxtp_4 CLK +1.2 %, D +1.1 to +1.4 %; nand4_2 +0.2 to +1.4 %; nand2_2 B +0.8 %; xor2_4
  within 0.12 %. Liberty delay means -0.01 to +0.15 % against B2.3 (nand4_2 -0.3 to -0.7 %); leakage unchanged.
- **Checks:** Pegasus DRC 0, LVS MATCH at three temperatures and antenna 0 for every re-drawn cell; LEF pins equal to
  the GDS. OpenROAD maf32 at 6.0 ns with B2's Genus netlist: detailed routing 0 violations with the B2.3 and with the
  B2.4 cells; with B2.4 the violations at these cells are gone by iteration 5 (B2.3: until iteration 15) and the first
  routing pass ends at iteration 12 (B2.3: 16). A route test with 24 instances of each re-drawn cell routes clean.
- **maf32 re-run with B2.4** (README "Results"; B2.3's trials move to `docs/details.md` as history): a new Genus
  synthesis at 4.9 ns and six Innovus trials, 2 of 6 clean, best 4.837 ns (B2.3: 4.871 ns), mean 4.902 ns (B2.3:
  4.924 ns); cell area +5.9 % and physical energy per cycle +4.5 % against B2.3's trials, the spread of a new
  synthesis (the cells differ from B2.3's by less than 0.3 % in delay). Against stock: best -9.8 %, mean -10.5 %.
- **Open Liberty added** in `lib/open/`: TT 25 C, SS -40 C, SS 150 C and FF -40 C files, each with 276 cells. The
  values are absolute, characterized with SolfEDA extraction and ngspice only, with no Quantus or Spectre.
  `lib/open/README.md` gives the method, the commands, the checks against Spectre and against `lib/`, and the limits.
  Delays are 12 to 19 % slower than `lib/` (median), because `lib/` keeps SkyWater-referenced timing. Internal energy
  agrees to 0.5 to 0.7 %.
- Every other cell is unchanged from B2.3 (`tests/check_release.py digest`).

## 2026.11.30-B2.3 (first public release)

- **Physical power.** `internal_power`, `leakage_power` and `cell_leakage_power` of the 34 cells of this project and
  of 253 of SkyWater's cells are absolute Spectre measurements on Quantus field-solver extractions, in the TT 25 C,
  SS -40 C, SS 150 C and FF -40 C Liberty files and in `lib/ccs/`. Exceptions keep SkyWater's values: the SS 100 C
  file, the input-pin energy of XOR / XNOR cells and the 91 uncharacterized don't-use cells.
- **and2_2 re-drawn for pin access:** legal via positions A 17 -> 774, B 17 -> 1,272, X 115 -> 1,584; same
  transistors, size and pins; delay +0.2 to +0.45 %, still faster than SkyWater's and2_2.
- **diode_2** has a Liberty group (pin capacitance and leakage, no timing arcs) in every Liberty file.
- Timing of every other cell is unchanged from B2.2 (checked by `tests/check_release.py digest`).
- Repository organized by view (`lib/`, `lef/`, `gds/`, `cdl/`, `spice/`, `verilog/`, `cadence/`), with the cell
  generators in `python/` and tool-free CI.

## B2 to B2.2 (2026.11.28 to 2026.11.29, internal)

- 32 cells of `sky130_fd_sc_hs` replaced by faster designs (hand-drawn, resized and transmission-gate cells) and
  nand2_12, nand2_16 added, on the `sky130_fd_sc_hs` Cadence kit 2026.11.27; timing from Spectre referenced to
  SkyWater's shipped tables; every cell wider than the 12.52 um gap between well-tap columns made don't-use.

## Base kit 2026.11.27

- Process file corrected to SkyWater's typical corner (contact to diffusion 182 ohm on N+, 600 ohm on P+, instead of
  15 ohm); every extracted netlist regenerated.
