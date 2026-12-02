# Open Liberty (`lib/open/`)

Liberty files of this release made with **open tools only**:

- SolfEDA extracts each cell's RC network from its GDS and writes the Liberty.
- ngspice simulates the extracted cells.
- No Quantus, no Spectre and no calibration to SkyWater's shipped tables are involved, so every value is absolute.

The Liberty in [`lib/`](..) keeps its timing referenced to SkyWater's shipped tables
([docs/details.md](../../docs/details.md)). Use this folder when you want timing that matches simulation of the drawn
layouts, or a library made without commercial tools, for example with Yosys and OpenROAD.

## Files

| File | Corner | How it was built |
|---|---|---|
| `sky130_fd_sc_hs__tt_025C_1v80_ccsnoise.lib.gz` | TT, 1.80 V, 25 C | the 17 cells re-drawn in B2.5 characterized in this build; the other 259 from the B2.4 open build, which built every cell |
| `sky130_fd_sc_hs__ss_n40C_1v60_ccsnoise.lib.gz` | SS, 1.60 V, -40 C | the 17 cells re-drawn in B2.5 characterized in this build; the other 259 from the B2.4 open build, which built every cell |
| `sky130_fd_sc_hs__ss_150C_1v60.lib.gz` | SS, 1.60 V, 150 C | the 17 cells re-drawn in B2.5 characterized in this build; the other 259 from the B2 open build |
| `sky130_fd_sc_hs__ff_n40C_1v95_ccsnoise.lib.gz` | FF, 1.95 V, -40 C | the 17 cells re-drawn in B2.5 characterized in this build; the other 259 from the B2 open build |
| `sky130_fd_sc_hs__<corner>.report.json` | one per corner | per cell: where the values come from, what was measured, and every flagged value |

- **File names:** they are those of `lib/`, so a flow can switch by pointing at this folder.
  - `_ccsnoise` is part of the corner's name in `lib/`; neither set has CCS data.
  - There is no SS 100 C file.
- **Library names:** they end in `_solfeda_B25`, for example `sky130_fd_sc_hs__tt_025C_1v80_ccsnoise_solfeda_B25`, so
  both sets can be loaded side by side.
- **Reused cells:** B2.5 re-characterized only the 17 cells it re-drew (inv_2, nand2_1, nand2_2, nand2_8, nand3_2,
  nand4_2, and2_2, and2_4, xor2_2, xor2_4, mux2i_2, mux2i_4, mux4_2, dfxtp_2, dfxtp_4, nand2_12, nand2_16). The other
  259 groups are byte-identical to the B2.4 open Liberty's: at TT and SS -40 C from the B2.4 build, which built every
  cell; at SS 150 C and FF -40 C from the B2 open build, made with the same SolfEDA code and settings. That reuse is
  valid because those cells' extracted netlists are byte-identical in the three builds at all three temperatures; in
  B2.4, 159 (SS 150 C) and 148 (FF -40 C) of them were also re-run and came out bit-identical. Each cell's source is in
  the report.

## Cells

The files hold 276 cells:

- all 34 sky130_faster cells;
- 240 of SkyWater's other logic cells: combinational cells, buffers, clock buffers and inverters, dfxtp_1, dfxbp_2,
  dlygate4sd1/2/3_1, fa, ha, maj3;
- conb_1, which has no transistors, so it has no arcs and leakage 0;
- diode_2, a generated group shaped like the upstream `sky130_fd_sc_hd__diode_2`. Its pin DIODE has a capacitance
  and its DC junction leakage, and it has no arcs.

These are the cells a synthesis and place-and-route flow for logic needs.

**Not in these files:** 103 cells that are in `lib/`. Use `lib/` for a design that needs them, or mark them don't-use:

- flip-flops with reset, set, enable or scan: `dfr*`, `dfs*`, `dfbb*`, `dfxbp_1`, `edf*`, `sdf*`, `sedf*`;
- latches: `dlr*`, `dlx*`;
- clock gates: `dlclkp_*`, `sdlclkp_*`;
- tri-state buffers and inverters: `ebufn_*`, `einvn_*`, `einvp_*`;
- delay cells: `clkdlyinv*`, `dlymetal6s*`;
- full adders: `fah*`;
- other logic: `mux4_1`, `mux4_4`, `nor4bb_*`, `o41a_*`, `or4bb_*`;
- `decap_4`, `decap_8`.

Physical-only cells (taps, fill and decap) need no Liberty.

## How it was made (SolfEDA)

[SolfEDA](../../python/README.md#install-solfeda)'s `solfeda.libchar` package characterizes a whole cell set. It
writes Liberty by putting the measured values into a structure Liberty: this release's file of the same corner, whose
units, templates, areas, pins, functions, `when` conditions, index grids and `max_transition` are kept. These files
were made with SolfEDA's `open-liberty` branch (based on commit `2878629`); the B2.5 cells with its `b25-cells`
worktree on the same commit, whose `libchar` also records the fastest sensitizing state beside each measured point
(not written to the Liberty) and writes the same values. The cell generators in
[`python/`](../../python/README.md) use SolfEDA commit `9c13cc4`.

The three steps (CELLS lists the cells; one view per corner: `tt`, `ss_cold`, `ss_hot`, `ff_cold`):

```sh
python -m solfeda.libchar extract WORK --release KIT --cells-file CELLS --temps 25 -40 150
python -m solfeda.libchar char WORK --liberty lib/sky130_fd_sc_hs__tt_025C_1v80_ccsnoise.lib.gz --view tt \
    --cells-file CELLS --release KIT --jobs 16
python -m solfeda.libchar write WORK --liberty lib/sky130_fd_sc_hs__tt_025C_1v80_ccsnoise.lib.gz --view tt \
    --out sky130_fd_sc_hs__tt_025C_1v80_ccsnoise.lib          # --pincap-window ramp is the default
```

`KIT` is the base Cadence kit tree with this release's 34 cells in place. `extract` takes each cell's GDS and CDL from
it, and `char` takes the corner's `sky130_digital_<corner>.spice` model cards from it.

### 1. Extraction

- **Extractor:** SolfEDA's RC extractor with its default `uniform` profile: uniform current density at contacts,
  gates and pin landings, distributed contacts and finite sheet access.
- **Capacitance:** 3D field capacitance from SolfEDA's GPU field solver (SYCL on CUDA), mesh 0.08 um.
- **Runs:** one extraction per cell; the network is rebuilt at 25, -40 and 150 C.
- **LVS:** SolfEDA's LVS of layout against CDL passes for every cell.

### 2. Characterization

ngspice 45.2 with the KLU solver and SkyWater's `sky130_fd_pr` model cards of the corner.

- **Combinational timing:**
  - Each input edge runs in its own transient from the DC state, with an ideal input ramp. Delay is measured at
    50 % and transition at 20-80 %.
  - Measured on a 7 x 8 subset of each slew x load grid: 7 slews, and 7 loads plus the first non-zero load. The
    other entries are filled by monotone PCHIP interpolation, in ns.
  - A group without `when` takes the worst case over its sensitizing side-input states.
- **Flip-flops:**
  - CLK to Q on the full grid, with a data slew of 100 ps.
  - Setup and hold by a search for a 10 % CLK-to-Q pushout, at 1 ps resolution and 5 fF, on a 5 x 5 subset of the
    constraint grid, PCHIP-filled.
- **Input pin capacitance, ramp window:**
  - The charge drawn from the input source only while its own ramp runs, divided by VDD.
  - Measured at slew `index_1[2]` (0.026 ns), with the outputs loaded by `index_2[1]`, as the maximum over the
    sensitizing side-input states, rise and fall separately. `capacitance` is their mean.
  - This is what NLDM timers (OpenSTA, Genus, Innovus) expect, and it reproduces SkyWater's values: for example
    inv_1 A is 3.13 fF against SkyWater's 2.95 fF.
  - The settle window, which adds the Miller charge after the input has crossed, comes out about 27 % higher. It is
    available as `--pincap-window settle`.
- **Internal energy:**
  - Supply energy less leakage and less the load's C VDD^2 on a rise, on 7 x 7 points (loads up to
    `max_capacitance`), PCHIP-filled.
  - Written in Liberty's output-pin convention.
  - Input-pin (hidden) energy is measured on 7 slews.
  - XOR and XNOR inputs get 0 hidden energy, because their switching arcs carry the whole energy.
- **Leakage:**
  - The DC operating point of every input state of each `when`, solved in its own deck with
    gmin = abstol = 1e-18 (ngspice's default gmin of 1e-12 S puts a pA floor under the junction leakage).
  - Flip-flops are clocked into the state first.
  - Each value is checked against the 1e-15 and default-gmin solutions, and the supply, ground and input currents
    must balance.
- **`max_capacitance`:** SkyWater's limit scaled by the ratio of the loads at which our transition tables and
  SkyWater's first reach 1 ns.
- **`min_pulse_width`:** SkyWater's value is kept.

### 3. Build time

The machine had 24 cores and 2 GPUs.

| Step | Time |
|---|---|
| Extraction of 274 cells at 3 temperatures | 57 min, 2 workers per GPU |
| TT characterization | 5.2 h, up to 30 ngspice threads |
| SS -40 C characterization | 4.6 h, run alongside TT |
| Writing the Liberty | about 2 min per corner |

B2.5's 17 cells were characterized on a second machine (2 GPUs, 20 threads) with the same settings, several cells and
views at once: 9.4 to 14.2 h of summed per-cell run time per corner, the longest cell (a flip-flop) 3.8 to 5.3 h.
Writing their groups into the B2.4 files took about 1 min per corner.

## Checks

- **Parsing:** each file reads with no errors in Yosys (`read_liberty -lib`) and in OpenSTA (OpenROAD
  `read_liberty`), with 276 cells each.
  - OpenSTA gives one warning, STA-1171 (`default_fanout_load` is 0), which comes from the library header, as in
    SkyWater's files.
  - `tests/check_release.py liberty` parses them in CI.
- **Against Spectre on Quantus field-solver extractions of the same layouts** (median absolute error, per corner):
  - delay 1.3 to 2.0 %; on average the open values are 0.5 to 2.8 % faster;
  - internal energy 0.8 to 1.2 %;
  - pin capacitance 0.6 to 0.7 % (SkyWater's cells).
- **Against `lib/`** (median):
  - **Delay is 12 to 19 % slower** in these files, 16 to 21 % on average. `lib/` is referenced to SkyWater's shipped
    tables, and those are faster than simulation of the extracted layouts: for SkyWater's own cells, these files are
    14 to 20 % slower than SkyWater's Liberty, and Spectre on Quantus extractions shows the same gap.
  - **Internal energy agrees to 0.5 to 0.7 %**, because the power in `lib/` is Spectre-measured too.
  - Pin capacitance differs by 5 to 7 %.
- **Reproducibility:** a second, independent build on another machine with other GPUs repeated the B2 open build for
  the 269 cells B2.4 did not change.
  - **Netlists:** the extracted netlists are byte-identical at all three temperatures.
  - **SS -40 C:** identical.
  - **TT:** 99.65 % of the measured delay points are identical. Five cells differ, by at most 0.15 % (0.03 ps in the
    Liberty), because the earlier build simulated several of them in one ngspice deck.
- **Effect of the B2.4 re-draws** (open B2.4 against open B2):
  - pin capacitance -0.2 to +2.9 %;
  - delay within +0.2 % on average;
  - the slowest arc of nand4_2 (now 10 sites) is -4.0 % at TT, -5.1 % at SS -40 C, -0.3 % at SS 150 C and -7.8 % at
    FF -40 C.

  These changes match `lib/`'s B2.4 changes in sign and size.
- **Reproducibility of the B2.5 build:** the second machine also re-ran the B2.4 layouts of the 18 hand-drawn cells with
  the same code and settings; written into the B2.4 files, those 72 groups (18 cells x 4 corners) are byte-identical to
  the B2.4 files. Before reuse, each B2.5 result was checked to come from the released GDS and to have the same
  measurement subsets as the B2.4 result of the cell.
- **Effect of the B2.5 re-draws** (open B2.5 against open B2.4):
  - delay -1.3 to +0.07 % on average per corner (and2_4 -0.9 to -1.3 %, xor2_2 -0.8 to -1.1 %, nand3_2 and nand4_2
    -0.4 to -1.1 %; the cleanups nand2_8, nand2_12, nand2_16 and dfxtp_2 +0.02 to +0.07 %);
  - pin capacitance -1.6 to +1.0 % (nand3_2, nand4_2, and2_2, and2_4 and xor2_2 B lower; nand2_2 A / B +0.5 / +1.0 %);
  - the largest entry of a table (slowest input, largest load) up to +0.6 % at TT and +1.4 % at FF -40 C in and2_2 and
    and2_4, which have two contacts instead of three on their p-row junctions.

  These changes match `lib/`'s B2.5 changes in sign and size.
- **In a design:** the same method applied to the B2 and stock layouts (before the B2.4 re-draws) was run through the
  Genus + Innovus maf32 flow. The mean achieved period was 5.957 ns for B2 against 6.540 ns for stock, 8.9 % faster.
  With `lib/` the same comparison gives 10.1 %. B2.4 and B2.5 have not been run through that flow with these files.

## Known limits

- **Leakage:** some states' tight-gmin DC solution lands on a wrong branch. Those states take the 1e-15 or
  default-gmin value, and the report flags them.
  - The largest case is mux4_2 at SS -40 C: 63 of 64 states, with a floor of about 50 pW.
  - Leakage at SS -40 C is at the pW level throughout.
- **Missing pieces:** no SS 100 C corner, no CCS data and no physical-only cells.
- **Approximations:**
  - setup and hold are searched on a 5 x 5 subset at 1 ps resolution;
  - `min_pulse_width` is SkyWater's value;
  - XOR and XNOR input-pin energy is 0.

## Using the files

- **OpenROAD / ORFS:** set the platform's Liberty files to these four (the TT file for a single-corner flow), and add
  the cells listed above to `DONT_USE_CELLS`.
- **Yosys:** use `read_liberty -lib`, then `dfflibmap -liberty` and `abc -liberty` with the TT file.
- **Genus / Innovus with this release's scripts:** the four corners the MMMC reads have these file names, so set
  `fdsc_lib_dir` to `lib/open` in `cadence/mmmc_fdsc.tcl` and `cadence/mmmc_fdsc_genus.tcl`. Cells that have no
  Liberty group are not available for synthesis.
