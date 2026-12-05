# Open Liberty (`lib/open/`)

Liberty files of this release made with **open tools only**:

- SolfEDA extracts each cell's RC network from its GDS and writes the Liberty.
- ngspice simulates the extracted cells.
- No Quantus, no Spectre and no calibration to SkyWater's shipped tables are involved, so every value is absolute.

Since B2.6 the Liberty in [`lib/`](..) is absolute as well: Spectre on Quantus field-solver extractions of the same
layouts ([docs/details.md](../../docs/details.md#what-changed-in-the-timing-reference-b26)). The two agree within about
2 % in delay (see [Checks](#checks)). Use this folder for a library made without commercial tools, for example with
Yosys and OpenROAD.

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
- **Library names:** they end in `_solfeda_B26`, for example `sky130_fd_sc_hs__tt_025C_1v80_ccsnoise_solfeda_B26`, so
  both sets can be loaded side by side.
- **Reused cells:** B2.5 re-characterized only the 17 cells it re-drew (inv_2, nand2_1, nand2_2, nand2_8, nand3_2,
  nand4_2, and2_2, and2_4, xor2_2, xor2_4, mux2i_2, mux2i_4, mux4_2, dfxtp_2, dfxtp_4, nand2_12, nand2_16). The other
  259 groups are byte-identical to the B2.4 open Liberty's: at TT and SS -40 C from the B2.4 build, which built every
  cell; at SS 150 C and FF -40 C from the B2 open build, made with the same SolfEDA code and settings. That reuse is
  valid because those cells' extracted netlists are byte-identical in the three builds at all three temperatures; in
  B2.4, 159 (SS 150 C) and 148 (FF -40 C) of them were also re-run and came out bit-identical. Each cell's source is in
  the report.
- **B2.6: settle-window pin capacitance.** B2.6 re-wrote every input pin capacitance (2,805 values per corner) with the
  settle window, from the same per-cell records; every other value is B2.5's. The records' ramp-window values reproduce
  the B2.5 files (2,804 of 2,805 per corner; one 0.01 fF rounding tie). Why: on two real maf32 paths simulated with
  Spectre, the ramp-window files timed 7 to 8 % fast and the settle-window files within 1 %
  ([docs/details.md](../../docs/details.md#what-changed-in-the-timing-reference-b26)).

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
    --out sky130_fd_sc_hs__tt_025C_1v80_ccsnoise.lib          # --pincap-window settle is the default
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
- **Input pin capacitance, settle window (since B2.6):**
  - The charge drawn from the input source from just before its ramp until the cell has settled, divided by VDD, so
    the Miller charge that flows after the input has crossed is included.
  - Measured at the fastest slew `index_1[0]` with no output load, as the maximum over the sensitizing side-input
    states, rise and fall separately. `capacitance` is their mean.
  - A real receiver draws that Miller charge inside its driver's edge: it barely moves the driver's 50 % point but
    stretches the second half of the edge, and the next stage's delay follows. With the settle window, NLDM timing of
    real maf32 paths and of gate chains tracks Spectre within 0 to 9 % (paths within 1 %); with the ramp window it was
    7 to 28 % fast.
  - The ramp window (the charge drawn only while the input's own ramp runs, at slew `index_1[2]` and load
    `index_2[1]`; B2.5's files) is about 23 to 29 % lower (median per corner over the 935 input pins). It is still
    available as `--pincap-window ramp`.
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
- **Against Spectre on Quantus field-solver extractions of the same layouts** (B2.5 files, median absolute error, per
  corner):
  - delay 1.3 to 2.0 %; on average the open values are 0.5 to 2.8 % faster;
  - internal energy 0.8 to 1.2 %;
  - pin capacitance 0.6 to 0.7 % (SkyWater's cells).
- **Against `lib/`** (B2.6; per corner, median over the 276 cells of each cell's median ratio open / `lib/`):
  - **delay 0.977 to 0.987**, transition 0.974 to 0.978: these files are 1 to 2 % faster than the Spectre values of
    `lib/`, the difference between the two extractions and simulators;
  - **pin capacitance 0.994 to 0.995**: both use the settle window;
  - internal energy agrees to 0.5 to 0.7 % (B2.5 measurement; unchanged).
  - Up to B2.5, `lib/` was referenced to SkyWater's shipped tables, and these files were 12 to 19 % slower than it
    (median): SkyWater's tables are faster than simulation of the extracted layouts.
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
