# sky130_faster B2.6: details

Background to the [README](../README.md): what changed in the timing reference in B2.6, the maf32 results in full, how the 34 cells were made and characterized,
the pin-access re-draws (and2_2 in B2.3, seven more cells in B2.4), the B2.5 re-draws and the known limits. Release history: [CHANGELOG.md](../CHANGELOG.md) and
[release_notes.md](release_notes.md).

## What changed in the timing reference (B2.6)

**Up to B2.5, `lib/` was referenced to SkyWater's shipped tables.** SkyWater's own cells carried SkyWater's shipped
timing, and each of the 34 cells carried SkyWater's table of its stock counterpart times (our cell / SkyWater's cell),
both simulated with Spectre on Quantus extractions. That kept the library on SkyWater's scale and made only the
difference between our cell and SkyWater's a simulation result.

**SkyWater's shipped tables are faster than simulation of the drawn layouts.** Spectre on Quantus field-solver
extractions of SkyWater's own layouts is about 1.2 times SkyWater's tables overall and 1.3 to 1.4 times at light load:
the tables lack most of each cell's own wire and diffusion capacitance, and that capacitance is most of the delay of a
lightly loaded cell. Two independent extractions (Quantus and SolfEDA's field solver) agree within 1 to 4 %.

**Whole maf32 paths confirm it.** Two critical paths of a routed B2.5 maf32 run were simulated at transistor level:
Spectre, every cell on the path and every receiver on its nets as a Quantus-extracted netlist, every net as its full
SPEF RC from the routed design, SS 1.60 V -40 C. Innovus with the B2.5 `lib/` timed them 29 to 32 % faster than
Spectre (4.98 against 7.29 ns and 5.08 against 7.19 ns). The open Liberty with settle-window pin capacitance timed
them within 1 % (+0.6 % and -0.9 %).

**So every period quoted from B2.0 to B2.5 is about 30 % optimistic** against SPICE of the drawn layouts. This
applies to the stock side of those comparisons as well (it used SkyWater's tables): the earlier "B2.x against stock"
ratios remain meaningful as relative comparisons, because both sides carried the same reference, but their absolute
periods do not hold.

**B2.6 writes absolute values.** Every number of `lib/` that was measured is this project's Spectre measurement,
with nothing scaled to SkyWater:

- the 34 sky130_faster cells: Spectre 25.1 on Quantus field-solver extractions of the cells as drawn in this release,
  at the corner temperature;
- SkyWater's other cells: the same measurement of SkyWater's layouts, from the stock Spectre library that this
  release also ships (`lib/stock_spectre/`), so that stock and sky130_faster are compared like for like;
- input pin capacitance: the **settle window** (the input charge drawn until the cell has settled, Miller charge
  included). The ramp window (charge drawn during the input's own transition) leaves out the Miller charge that a
  real receiver draws inside its driver's edge; on the two maf32 paths it timed 7 to 8 % fast.

Not changed: functions, pins, `when` conditions, templates, index grids, areas and every other attribute of the
Liberty files.

## maf32 results in full

`maf32` is a two-stage binary32 fused multiply-add (about 16,000 cell instances). B2.6 compares this library with
SkyWater's cells **with both sides at Spectre values**: this library's `lib/` against `lib/stock_spectre/`, SkyWater's
cells measured the same way (Spectre on Quantus extractions, settle-window pin capacitance). The B2.5 and earlier trials
below (history) used Liberty referenced to SkyWater's shipped tables and are about 30 % optimistic in absolute terms
([what changed](#what-changed-in-the-timing-reference-b26)).

- **Synthesis:** one Genus synthesis per library at 7.0 ns, the same target for both, with the same recipe.
- **Place and route:** trials at 7.0 ns (floorplan utilization 0.549 to 0.551, two clock-latency schedules), then at
  tighter targets on the same netlist until a target no longer closed. Every trial was signed off with Pegasus DRC and
  full-chip LVS.
- **Clock schedule:** the CCOpt insertion-delay targets of the stage-1 and result registers (LAT1 / LAT2) are part of
  the recipe. The recipe values (1.43 / 2.01 ns) leave the stage-1 -> result paths short of time, because the result
  register drives the outputs directly and its 2 ns output budget goes unused. Moving LAT2 later (L 1.58 / 2.75,
  M 1.78 / 3.05, N 1.98 / 3.45 ns) gives that time to those paths. The same schedules were used for both libraries.
- **CTS maximum transition 0.26 ns** in every trial. The recipe's 0.21 ns is below what CCOpt can reach with the larger
  settle-window pin capacitances (it stops at 0.252 ns).

The achieved period is the target minus the worst setup slack over the three setup views. "Clean" means setup and
hold slack >= 0 in every view, Pegasus DRC 0 and LVS MATCH. Values are the mean of the trials with the range in
brackets.

#### The trials at the common 7.0 ns target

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

[![maf32: best achieved period, cell area, power and energy per cycle](maf32/maf32_summary.png)](maf32/maf32_summary_full.png)

#### Minimum period: every target tried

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

The stock 6.7 ns trial failed twice, identically, in post-route optimization (worst slack +0.09 ns before it, then
-3.3 ns); its 6.6 ns trials missed by 3 ps and by 0.14 ns. A second stock netlist synthesized with the result-stage
latency 1.6 ns later (`sf_STKspL26_p66`) missed 6.6 ns by 0.11 ns. B2.6 missed 6.5 ns by 0.21 ns and 6.4 ns
(schedule 2.18 / 3.85 ns) by 0.80 ns.

#### Same design re-timed with the open Liberty

Each routed database re-timed in Innovus (signoff STA, the run's own SPEF) with the open Liberty instead of the
Spectre Liberty it was built with: B2.6 runs with `lib/open/`, stock runs with the open stock Liberty made the same
way (SolfEDA extraction, ngspice, settle window). Worst-view achieved period:

| Run | Target ns | Achieved, lib/ ns | Achieved, lib/open ns | open / lib/ |
|---|---:|---:|---:|---:|
| `sf_STKsp26L_p70` | 7.0 | 6.938 | 6.923 | 0.998 |
| `sf_STKsp26L_p70_u549` | 7.0 | 6.902 | 6.897 | 0.999 |
| `sf_STKsp26M_p68` | 6.8 | 6.803 | 6.777 | 0.996 |
| `sf_STKsp26P_p66` | 6.6 | 6.601 | 6.562 | 0.994 |
| `sf_STKspL26_p66` | 6.6 | 6.704 | 6.700 | 0.999 |
| `sf_B26_p70` | 7.0 | 6.697 | 6.638 | 0.991 |
| `sf_B26_p70_u549` | 7.0 | 6.883 | 6.874 | 0.999 |
| `sf_B26L_p70` | 7.0 | 6.457 | 6.410 | 0.993 |
| `sf_B26L_p70_u549` | 7.0 | 6.751 | 6.676 | 0.989 |
| `sf_B26M_p68` | 6.8 | 6.671 | 6.727 | 1.008 |
| `sf_B26N_p66` | 6.6 | 6.608 | 6.513 | 0.986 |
| `sf_B26N_p65` | 6.5 | 6.728 | 6.653 | 0.989 |
| `sf_B26P_p64` | 6.4 | 7.201 | 7.131 | 0.990 |

The open Liberty gives 0.986 to 1.008 times the Spectre period (mean 0.993 for B2.6, 0.997 for stock). On the same
200 worst paths per view the data-path delay is 2 to 3 % shorter with the open Liberty, for both libraries. Before
B2.6 the same comparison gave 1.06 to 1.34 (`lib/` then on SkyWater's scale, the open Liberty with ramp-window pin
capacitance).

<details><summary>Per trial, and power by component and corner</summary>

#### Per trial

| Library | Run (target) | Util | Achieved ns | Clean | Setup WNS ns: SS -40 / SS 150 / TT | Hold WNS ns | Cell area um2 | Core area um2 | Instances | Power TT mW: physical (own) | Energy/cycle pJ: physical (own) | Internal / switching / leakage mW, physical | Pegasus / LVS |
|---|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|
| Stock (Spectre) | `sf_STKsp26_p70` (7.0 ns) | 0.550 | 7.245 | no | -0.245 / +0.033 / +2.096 | +0.047 | 195,705 | 260,696 | 18,528 | 57.2 (57.2) | 400 (400) | 29.31 / 27.85 / 0.012 | 0 / MATCH |
| Stock (Spectre) | `sf_STKsp26_p70_u549` (7.0 ns) | 0.549 | 7.118 | no | -0.118 / +0.073 / +2.176 | +0.051 | 199,181 | 261,185 | 18,966 | 57.3 (57.3) | 401 (401) | 29.58 / 27.74 / 0.012 | 0 / MATCH |
| Stock (Spectre) | `sf_STKsp26_p70_u551` (7.0 ns) | 0.551 | 7.613 | no | -0.613 / -0.271 / +2.016 | -0.060 | 204,680 | 260,207 | 19,474 | 59.1 (59.1) | 413 (413) | 30.04 / 29.02 / 0.012 | 0 / MATCH |
| Stock (Spectre) | `sf_STKsp26L_p70` (7.0 ns) | 0.550 | 6.941 | yes | +0.059 / +0.149 / +2.275 | +0.050 | 171,607 | 260,696 | 15,868 | 52.7 (52.7) | 369 (369) | 27.46 / 25.20 / 0.0099 | 0 / MATCH |
| Stock (Spectre) | `sf_STKsp26L_p70_u549` (7.0 ns) | 0.549 | 6.898 | yes | +0.102 / +0.223 / +2.230 | +0.046 | 185,258 | 261,185 | 17,360 | 54.6 (54.6) | 382 (382) | 28.36 / 26.21 / 0.011 | 0 / MATCH |
| Stock (Spectre) | `sf_STKsp26M_p68` (6.8 ns) | 0.550 | 6.794 | yes | +0.006 / +0.068 / +2.069 | +0.048 | 179,208 | 260,696 | 16,504 | 56.4 (56.4) | 383 (383) | 29.10 / 27.27 / 0.01 | 0 / MATCH |
| Stock (Spectre) | `sf_STKsp26P_p67` (6.7 ns) | 0.550 | 10.008 | no | -3.308 / -2.020 / +1.294 | +0.041 | 177,514 | 260,696 | 16,570 | 56.7 (56.7) | 380 (380) | 28.98 / 27.70 / 0.01 | 0 / MATCH |
| Stock (Spectre) | `sf_STKsp26P_p67b` (6.7 ns) | 0.550 | 10.008 | no | -3.308 / -2.020 / +1.294 | +0.041 | 177,514 | 260,696 | 16,570 | 56.7 (56.7) | 380 (380) | 28.98 / 27.70 / 0.01 | 0 / MATCH |
| Stock (Spectre) | `sf_STKsp26N_p66` (6.6 ns) | 0.550 | 6.739 | no | -0.139 / -0.070 / +1.966 | +0.048 | 180,582 | 260,696 | 16,897 | 58.0 (58.0) | 383 (383) | 29.68 / 28.34 / 0.01 | 0 / MATCH |
| Stock (Spectre) | `sf_STKsp26P_p66` (6.6 ns) | 0.550 | 6.603 | no | -0.003 / +0.089 / +2.044 | +0.050 | 182,660 | 260,696 | 17,054 | 57.5 (57.5) | 379 (379) | 29.61 / 27.84 / 0.011 | 0 / MATCH |
| Stock (Spectre) | `sf_STKspL26_p66` (6.6 ns) | 0.550 | 6.709 | no | -0.109 / +0.005 / +1.987 | +0.050 | 174,293 | 241,074 | 16,440 | 52.1 (52.1) | 344 (344) | 26.14 / 25.97 / 0.0095 | 0 / MATCH |
| sky130_faster B2.6 | `sf_B26_p70` (7.0 ns) | 0.550 | 6.703 | yes | +0.297 / +0.393 / +2.433 | +0.050 | 206,369 | 321,454 | 15,264 | 77.8 (77.8) | 544 (544) | 36.83 / 40.92 / 0.0098 | 0 / MATCH |
| sky130_faster B2.6 | `sf_B26_p70_u549` (7.0 ns) | 0.549 | 6.880 | yes | +0.120 / +0.324 / +2.404 | +0.048 | 209,362 | 321,998 | 15,386 | 79.7 (79.7) | 558 (558) | 37.76 / 41.92 / 0.0098 | 0 / MATCH |
| sky130_faster B2.6 | `sf_B26L_p70` (7.0 ns) | 0.550 | 6.463 | yes | +0.537 / +0.601 / +2.568 | +0.052 | 206,943 | 321,454 | 15,332 | 78.1 (78.1) | 547 (547) | 36.98 / 41.08 / 0.0098 | 0 / MATCH |
| sky130_faster B2.6 | `sf_B26L_p70_u549` (7.0 ns) | 0.549 | 6.747 | yes | +0.253 / +0.386 / +2.409 | +0.051 | 209,860 | 321,998 | 15,426 | 79.9 (79.9) | 559 (559) | 37.85 / 42.04 / 0.0099 | 0 / MATCH |
| sky130_faster B2.6 | `sf_B26M_p68` (6.8 ns) | 0.550 | 6.663 | yes | +0.137 / +0.207 / +2.222 | +0.052 | 216,419 | 321,454 | 16,360 | 82.3 (82.3) | 560 (560) | 39.12 / 43.17 / 0.01 | 0 / MATCH |
| sky130_faster B2.6 | `sf_B26N_p66` (6.6 ns) | 0.550 | 6.596 | yes | +0.004 / +0.118 / +2.067 | +0.047 | 233,953 | 321,454 | 17,908 | 87.9 (87.9) | 580 (580) | 41.57 / 46.29 / 0.011 | 0 / MATCH |
| sky130_faster B2.6 | `sf_B26N_p65` (6.5 ns) | 0.550 | 6.709 | no | -0.209 / +0.127 / +1.896 | +0.021 | 241,780 | 321,454 | 18,443 | 90.6 (90.6) | 589 (589) | 42.60 / 47.96 / 0.012 | 0 / MATCH |
| sky130_faster B2.6 | `sf_B26P_p64` (6.4 ns) | 0.550 | 7.197 | no | -0.797 / -0.039 / +1.590 | +0.048 | 226,401 | 321,454 | 17,282 | 88.3 (88.3) | 565 (565) | 42.05 / 46.27 / 0.01 | 0 / MATCH |

#### Power by component (means of the trials; the run's own clock, vectorless activity)

| Library | View | Liberty | Internal mW | Switching mW | Leakage mW | Total mW |
|---|---|---|---:|---:|---:|---:|
| Stock (Spectre) | SS 1.60 V -40 C | physical | 21.49 | 21.08 | 7.6e-06 | 42.57 |
| Stock (Spectre) | SS 1.60 V -40 C | own | 21.49 | 21.08 | 7.6e-06 | 42.57 |
| Stock (Spectre) | SS 1.60 V 150 C | physical | 24.71 | 22.18 | 0.097 | 46.99 |
| Stock (Spectre) | SS 1.60 V 150 C | own | 24.71 | 22.18 | 0.097 | 46.99 |
| Stock (Spectre) | TT 1.80 V 25 C | physical | 28.84 | 27.35 | 0.011 | 56.20 |
| Stock (Spectre) | TT 1.80 V 25 C | own | 28.84 | 27.35 | 0.011 | 56.20 |
| Stock (Spectre) | FF 1.95 V -40 C | physical | 33.28 | 31.49 | 0.014 | 64.79 |
| Stock (Spectre) | FF 1.95 V -40 C | own | 33.28 | 31.49 | 0.014 | 64.79 |
| sky130_faster B2.6 | SS 1.60 V -40 C | physical | 29.97 | 33.62 | 1e-05 | 63.59 |
| sky130_faster B2.6 | SS 1.60 V -40 C | own | 29.97 | 33.62 | 1e-05 | 63.59 |
| sky130_faster B2.6 | SS 1.60 V 150 C | physical | 33.51 | 35.70 | 0.10 | 69.31 |
| sky130_faster B2.6 | SS 1.60 V 150 C | own | 33.51 | 35.70 | 0.10 | 69.31 |
| sky130_faster B2.6 | TT 1.80 V 25 C | physical | 39.35 | 43.71 | 0.01 | 83.06 |
| sky130_faster B2.6 | TT 1.80 V 25 C | own | 39.35 | 43.71 | 0.01 | 83.06 |
| sky130_faster B2.6 | FF 1.95 V -40 C | physical | 44.37 | 50.10 | 0.012 | 94.48 |
| sky130_faster B2.6 | FF 1.95 V -40 C | own | 44.37 | 50.10 | 0.012 | 94.48 |

</details>

The run data are in [maf32/runs.json](maf32/runs.json); `python3 docs/maf32/make_tables.py` prints these
tables and draws the figure (`--history B25` / `--history B24` / `--history B2`: the tables of the earlier trials
below).

**Flow.** Genus 25.15 with retiming, a minimum drive strength of 2 and per-view clock latencies as clock-tree
synthesis reaches them after routing, so that synthesis sees the clock schedule of the routed design. Innovus 20.16:
floorplan at utilization 0.549 to 0.551, power grid, well taps every 13 um, placement, clock-tree synthesis with an
explicit two-stage clock schedule (LAT1 / LAT2 above), routing, post-route setup and hold optimization with Quantus
extraction, fill. Then Pegasus DRC (127 checks) and full-chip LVS. Setup views SS 1.60 V -40 C, SS 1.60 V 150 C and
TT 1.80 V 25 C; hold view FF 1.95 V -40 C.

### B2.5's maf32 trials (history)

Until B2.6 the README showed six trials of B2.5 against six stock trials. **Both sides used Liberty referenced to
SkyWater's shipped tables** (B2.5: shipped x our cell / SkyWater's cell; stock: SkyWater's shipped Liberty), about
30 % optimistic against Spectre of the drawn layouts: the relative comparison holds, the absolute periods do not.
Each library was synthesized and placed and routed at its own best-effort maximum speed (stock 5.3 ns, B2.5 4.9 ns),
six trials each, at CTS maximum transition 0.21 ns.

| | Stock (SkyWater) | sky130_faster B2.5 |
|---|---:|---:|
| Target clock period (synthesis and place and route) | 5.3 ns | 4.9 ns |
| Trials / clean | 6 / 0 | 6 / 5 |
| **Achieved period**, best clean trial | - | **4.840 ns** |
| **Achieved period**, best trial | **5.361 ns** | **4.840 ns** |
| Achieved period, mean (min to max) | 5.476 (5.361 to 5.546) ns | 4.872 (4.840 to 4.920) ns |
| Worst setup slack, SS 1.60 V -40 C | -0.175 (-0.246 to -0.061) ns | +0.047 (+0.012 to +0.078) ns |
| Worst setup slack, SS 1.60 V 150 C | -0.079 (-0.189 to +0.004) ns | +0.034 (-0.020 to +0.060) ns |
| Worst setup slack, TT 1.80 V 25 C | +1.279 (+1.216 to +1.341) ns | +1.201 (+1.174 to +1.224) ns |
| Worst hold slack, FF 1.95 V -40 C (the hold view) | +0.038 (+0.019 to +0.051) ns | +0.036 (+0.020 to +0.049) ns |
| Cell area (standard cells without fill and taps) | 171,218 (165,514 to 176,713) um2 | 212,704 (206,280 to 217,702) um2 |
| Core area | 292,603 (291,308 to 293,898) um2 | 368,197 (366,556 to 369,745) um2 |
| Cell instances (without fill and taps) | 15,756 (15,183 to 16,276) | 15,849 (15,512 to 16,137) |
| **Total power, TT, physical Liberty** | **72.9** (69.1 to 76.1) mW | **103.7** (99.9 to 107.4) mW |
| **Energy per cycle, TT, physical Liberty** | **387** (366 to 404) pJ | **508** (489 to 526) pJ |
| Total power, TT, each run's own Liberty | 77.5 (73.3 to 81.2) mW | 103.7 (99.9 to 107.4) mW |
| Energy per cycle, TT, own Liberty | 411 (389 to 430) pJ | 508 (489 to 526) pJ |
| Pegasus DRC / full-chip LVS | all 0 / all MATCH | all 0 / all MATCH |
| Innovus verify_drc / process antenna | 2, 1, 2, 2, 2, 2 / 0, 0, 1, 0, 1, 0 | 2, 2, 2, 2, 2, 2 / 0, 1, 0, 0, 0, 0 |

**What the numbers say.**
- **Speed:** this library closes timing at 4.840 ns, 9.7 % below the best stock trial (5.361 ns, which did not close
  its 5.3 ns target); on average over the six trials the achieved period is 11.0 % shorter (4.872 against 5.476 ns).
  Five of its six trials are clean.
- **Size and power:** it gets there with a larger design. At the tighter target Genus and Innovus size the logic up:
  cell area +24 %, core +26 % at the same utilization, instances +0.6 %. Physical power at TT is +42 % (103.7 against
  72.9 mW) and energy per cycle +31 % (508 against 387 pJ). Switching power alone, which depends only on the
  capacitance switched and the clock, is +52 % (50.8 against 33.5 mW).
- **Most of that is the price of the 4.9 ns target, not of the cells.** A single extra trial of the stock library
  synthesized at 4.9 ns needed 213,569 um2 of cells (+25 % over stock at 5.3 ns) and still reached only 5.825 ns;
  this library uses about the same cell area (212,704 um2) and meets the clock. These are results at each library's
  own maximum speed, not at equal frequency.
- **Physical against own Liberty:** this library's own Liberty carries physical power, so its two numbers are the
  same. Re-powering stock with the physical Liberty lowers its total power at TT by 6 %, all of it internal power
  (-10 %); this library's energy per cycle is 1.31 times stock's with physical power, against 1.24 times with each
  run's own Liberty. The shipped input-pin (hidden) power of the NAND family is inflated, and under vectorless
  activity it is a large share of internal power (per cell type: stock nand2_2 -25 %, nand3_2 -31 %, o21ai_4 -44 %).
  In the other direction, the measured output-pin energy of flip-flops and buffers is about 1.3 times SkyWater's
  (dfxtp_2 +36 %, buf_4 / buf_8 +47 to 49 %, clkbuf_16 +72 %). Leakage is negligible at TT either way (about
  0.01 mW); at SS 150 C the shipped Liberty's leakage alone is 36 mW for stock, against 0.08 mW measured.
- **Against B2.4's trials** ([below](#b24s-maf32-trials-history)): each library has one synthesis, B2.5 afresh on its own
  Liberty. B2.5's best trial is 0.003 ns slower and its mean 0.030 ns faster (4.872 against 4.902 ns); five trials
  are clean instead of two. Its routed designs have 15 % less cell area and 15 % less physical power and energy per
  cycle, but that does not come from the cells: the two syntheses are within 1 % in area (202,242 against 204,215
  um2), and the difference arises in Innovus's optimization after synthesis, where B2.4's design grew by about 22 %
  and B2.5's by about 5 % (fewer nand2_12, buf_1, buf_4 / buf_8 and clock inverters added). Placed and routed from one
netlist (B2's Genus netlist, in OpenROAD), the B2.4 and B2.5 cells give the same period (5.290 against 5.292 ns, best
of two runs) and the same cell area and energy within 0.3 % (230,299 against 230,964 um2, 305 against 306 pJ). The seventeen re-drawn
  cells are 0 to 2 % faster than B2.4's in Spectre (three cleanups up to 0.13 % slower), so a difference of this size
  between two syntheses and their trials is the spread of the flow, not a property of the cells.
- **Checks:** every run has Pegasus DRC 0 and full-chip LVS MATCH. Innovus's own `verify_drc` reports 2 met1 spacing
  markers on the power-grid special wires in every run (Pegasus finds none there), and one run (`sf_B25sched_p49_u548`)
  has one Innovus process-antenna violation; two stock runs have one each (met2 on a clock net).

**Two power numbers.** Power is Innovus `report_power` after post-route extraction, vectorless (primary inputs 0.2,
sequential elements 0.1), at each run's own clock; energy per cycle = total power x clock period.
- **Physical (the headline):** both sides with Liberty whose power comes from one method, absolute Spectre
  measurements on Quantus field-solver extractions of each cell. For this library that is its own Liberty (B2.5);
  for stock it is SkyWater's Liberty with its timing unchanged and its power replaced by the same measurement of
  SkyWater's own cells. The comparison is like for like.
- **Own Liberty:** each run's Liberty as used in the run: SkyWater's shipped power for stock, this library's own
  (physical) power for B2.5. SkyWater's shipped power is not a physical measurement in two respects
  ([release_notes.md](release_notes.md)): its leakage at SS -40 C is a median 3,400 times its TT value, where
  sub-threshold leakage at -40 C should be far below TT; and its input-pin (hidden) energy is about twenty times what
  we measure, apparently including the charging of the input pin itself, which Innovus already counts as switching
  power.
- Switching power (net and pin capacitance x VDD^2 x activity) is the same under both Liberty files. Only internal
  and leakage power differ.

<details><summary>B2.5: per trial, and power by component and corner</summary>

#### Per trial (B2.5)

| Library | Run | Util | Achieved ns | Clean | Setup WNS ns: SS -40 / SS 150 / TT | Hold WNS ns | Cell area um2 | Core area um2 | Instances | Power TT mW: physical (own) | Energy/cycle pJ: physical (own) | Internal / switching / leakage mW, physical | Pegasus / LVS |
|---|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|
| Stock (SkyWater) | `sf_STa53_p53` | 0.550 | 5.361 | no | -0.061 / +0.004 / +1.339 | +0.036 | 165,514 | 292,344 | 15,183 | 69.1 (73.3) | 366 (389) | 37.75 / 31.36 / 0.0084 | 0 / MATCH |
| Stock (SkyWater) | `sf_STa53_p53_u547` | 0.547 | 5.421 | no | -0.121 / -0.019 / +1.341 | +0.048 | 168,967 | 293,898 | 15,541 | 71.0 (75.4) | 376 (399) | 38.59 / 32.37 / 0.0085 | 0 / MATCH |
| Stock (SkyWater) | `sf_STa53_p53_u548` | 0.548 | 5.471 | no | -0.171 / -0.095 / +1.277 | +0.019 | 170,931 | 293,380 | 15,683 | 73.5 (78.0) | 390 (413) | 39.56 / 33.93 / 0.0086 | 0 / MATCH |
| Stock (SkyWater) | `sf_STa53_p53_u549` | 0.549 | 5.546 | no | -0.246 / -0.189 / +1.216 | +0.051 | 173,195 | 292,862 | 16,116 | 74.0 (78.6) | 392 (416) | 39.87 / 34.09 / 0.0088 | 0 / MATCH |
| Stock (SkyWater) | `sf_STa53_p53_u551` | 0.551 | 5.525 | no | -0.225 / -0.038 / +1.262 | +0.047 | 171,986 | 291,826 | 15,735 | 74.0 (78.6) | 392 (416) | 40.05 / 33.94 / 0.0087 | 0 / MATCH |
| Stock (SkyWater) | `sf_STa53_p53_u552` | 0.552 | 5.529 | no | -0.229 / -0.134 / +1.241 | +0.030 | 176,713 | 291,308 | 16,276 | 76.1 (81.2) | 404 (430) | 40.89 / 35.24 / 0.009 | 0 / MATCH |
| sky130_faster B2.5 | `sf_B25sched_p49_u547` | 0.547 | 4.888 | yes | +0.036 / +0.012 / +1.189 | +0.038 | 217,200 | 369,745 | 16,058 | 107.4 (107.4) | 526 (526) | 54.86 / 52.53 / 0.0096 | 0 / MATCH |
| sky130_faster B2.5 | `sf_B25sched_p49_u548` | 0.548 | 4.878 | yes | +0.022 / +0.054 / +1.218 | +0.021 | 206,280 | 369,163 | 15,512 | 99.9 (99.9) | 489 (489) | 50.89 / 48.96 / 0.0089 | 0 / MATCH |
| sky130_faster B2.5 | `sf_B25sched_p49_u549` | 0.549 | 4.840 | yes | +0.069 / +0.060 / +1.224 | +0.020 | 207,643 | 368,581 | 15,631 | 100.1 (100.1) | 491 (491) | 50.96 / 49.16 / 0.009 | 0 / MATCH |
| sky130_faster B2.5 | `sf_B25sched_p49` | 0.550 | 4.920 | no | +0.012 / -0.020 / +1.174 | +0.049 | 217,702 | 368,000 | 16,137 | 106.9 (106.9) | 524 (524) | 54.45 / 52.42 / 0.0096 | 0 / MATCH |
| sky130_faster B2.5 | `sf_B25sched_p49_u551` | 0.551 | 4.861 | yes | +0.066 / +0.039 / +1.189 | +0.042 | 217,416 | 367,135 | 16,103 | 106.6 (106.6) | 522 (522) | 54.44 / 52.17 / 0.0097 | 0 / MATCH |
| sky130_faster B2.5 | `sf_B25sched_p49_u552` | 0.552 | 4.843 | yes | +0.078 / +0.057 / +1.214 | +0.046 | 209,985 | 366,556 | 15,651 | 101.2 (101.2) | 496 (496) | 51.71 / 49.48 / 0.0092 | 0 / MATCH |

#### Power by component (B2.5; means of the trials; the run's own clock, vectorless activity)

| Library | View | Liberty | Internal mW | Switching mW | Leakage mW | Total mW |
|---|---|---|---:|---:|---:|---:|
| Stock (SkyWater) | SS 1.60 V -40 C | physical | 29.12 | 25.76 | 7.2e-06 | 54.88 |
| Stock (SkyWater) | SS 1.60 V -40 C | own | 30.82 | 25.76 | 5.95 | 62.53 |
| Stock (SkyWater) | SS 1.60 V 150 C | physical | 33.96 | 27.34 | 0.083 | 61.39 |
| Stock (SkyWater) | SS 1.60 V 150 C | own | 36.54 | 27.34 | 35.63 | 99.52 |
| Stock (SkyWater) | TT 1.80 V 25 C | physical | 39.45 | 33.49 | 0.0087 | 72.95 |
| Stock (SkyWater) | TT 1.80 V 25 C | own | 44.01 | 33.49 | 0.0018 | 77.50 |
| Stock (SkyWater) | FF 1.95 V -40 C | physical | 45.46 | 38.47 | 0.011 | 83.94 |
| Stock (SkyWater) | FF 1.95 V -40 C | own | 52.49 | 38.47 | 13.52 | 104.48 |
| sky130_faster B2.5 | SS 1.60 V -40 C | physical | 40.45 | 39.26 | 1e-05 | 79.70 |
| sky130_faster B2.5 | SS 1.60 V -40 C | own | 40.45 | 39.26 | 1e-05 | 79.70 |
| sky130_faster B2.5 | SS 1.60 V 150 C | physical | 45.30 | 42.02 | 0.097 | 87.42 |
| sky130_faster B2.5 | SS 1.60 V 150 C | own | 45.30 | 42.02 | 0.097 | 87.42 |
| sky130_faster B2.5 | TT 1.80 V 25 C | physical | 52.89 | 50.78 | 0.0093 | 103.68 |
| sky130_faster B2.5 | TT 1.80 V 25 C | own | 52.89 | 50.78 | 0.0093 | 103.68 |
| sky130_faster B2.5 | FF 1.95 V -40 C | physical | 59.04 | 57.98 | 0.011 | 117.03 |
| sky130_faster B2.5 | FF 1.95 V -40 C | own | 59.04 | 57.98 | 0.011 | 117.03 |

</details>

### B2.4's maf32 trials (history)

Until B2.5 the README showed six trials of B2.4 against the same six stock trials, with the same flow: a Genus
synthesis at 4.9 ns on the B2.4 release and six Innovus trials (UTIL 0.547 to 0.552), with full reports on its own
Liberty, which carries physical power. They used B2.4's layouts of the seventeen cells re-drawn in B2.5.

| | Stock (SkyWater) | sky130_faster B2.4 |
|---|---:|---:|
| Target clock period (synthesis and place and route) | 5.3 ns | 4.9 ns |
| Trials / clean | 6 / 0 | 6 / 2 |
| **Achieved period**, best clean trial | - | **4.837 ns** |
| **Achieved period**, best trial | **5.361 ns** | **4.837 ns** |
| Achieved period, mean (min to max) | 5.476 (5.361 to 5.546) ns | 4.902 (4.837 to 4.943) ns |
| Worst setup slack, SS 1.60 V -40 C | -0.175 (-0.246 to -0.061) ns | -0.001 (-0.043 to +0.063) ns |
| Worst setup slack, SS 1.60 V 150 C | -0.079 (-0.189 to +0.004) ns | +0.027 (-0.037 to +0.097) ns |
| Worst setup slack, TT 1.80 V 25 C | +1.279 (+1.216 to +1.341) ns | +1.206 (+1.176 to +1.239) ns |
| Worst hold slack, FF 1.95 V -40 C (the hold view) | +0.038 (+0.019 to +0.051) ns | +0.034 (-0.009 to +0.050) ns |
| Cell area (standard cells without fill and taps) | 171,218 (165,514 to 176,713) um2 | 250,134 (243,502 to 256,617) um2 |
| Core area | 292,603 (291,308 to 293,898) um2 | 371,782 (370,036 to 373,532) um2 |
| Cell instances (without fill and taps) | 15,756 (15,183 to 16,276) | 17,942 (17,524 to 18,350) |
| **Total power, TT, physical Liberty** | **72.9** (69.1 to 76.1) mW | **122.2** (120.0 to 124.7) mW |
| **Energy per cycle, TT, physical Liberty** | **387** (366 to 404) pJ | **599** (588 to 611) pJ |
| Total power, TT, each run's own Liberty | 77.5 (73.3 to 81.2) mW | 122.2 (120.0 to 124.7) mW |
| Energy per cycle, TT, own Liberty | 411 (389 to 430) pJ | 599 (588 to 611) pJ |
| Pegasus DRC / full-chip LVS | all 0 / all MATCH | all 0 / all MATCH |
| Innovus verify_drc / process antenna | 2, 1, 2, 2, 2, 2 / 0, 0, 1, 0, 1, 0 | 2, 2, 3, 3, 2, 2 / 0, 0, 0, 0, 0, 0 |

B2.4 closed timing at 4.837 ns, 9.8 % below the best stock trial (mean 4.902 ns, -10.5 %), with two of six trials
clean, cell area +46 %, physical power at TT +67 % and energy per cycle +55 %. **B2.5 against B2.4:** best +0.003 ns,
mean -0.030 ns, five clean trials instead of two, cell area, power and energy per cycle -15 %. Each library has one
synthesis (202,242 against 204,215 um2, -1 %); the 15 % comes from Innovus's optimization after synthesis (B2.4's
design grew by about 22 %, B2.5's by about 5 %), not from the cells, which differ by 0 to 2 % in delay.

<details><summary>B2.4: per trial, and power by component and corner</summary>

#### Per trial (B2.4)

| Library | Run | Util | Achieved ns | Clean | Setup WNS ns: SS -40 / SS 150 / TT | Hold WNS ns | Cell area um2 | Core area um2 | Instances | Power TT mW: physical (own) | Energy/cycle pJ: physical (own) | Internal / switching / leakage mW, physical | Pegasus / LVS |
|---|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|
| Stock (SkyWater) | `sf_STa53_p53` | 0.550 | 5.361 | no | -0.061 / +0.004 / +1.339 | +0.036 | 165,514 | 292,344 | 15,183 | 69.1 (73.3) | 366 (389) | 37.75 / 31.36 / 0.0084 | 0 / MATCH |
| Stock (SkyWater) | `sf_STa53_p53_u547` | 0.547 | 5.421 | no | -0.121 / -0.019 / +1.341 | +0.048 | 168,967 | 293,898 | 15,541 | 71.0 (75.4) | 376 (399) | 38.59 / 32.37 / 0.0085 | 0 / MATCH |
| Stock (SkyWater) | `sf_STa53_p53_u548` | 0.548 | 5.471 | no | -0.171 / -0.095 / +1.277 | +0.019 | 170,931 | 293,380 | 15,683 | 73.5 (78.0) | 390 (413) | 39.56 / 33.93 / 0.0086 | 0 / MATCH |
| Stock (SkyWater) | `sf_STa53_p53_u549` | 0.549 | 5.546 | no | -0.246 / -0.189 / +1.216 | +0.051 | 173,195 | 292,862 | 16,116 | 74.0 (78.6) | 392 (416) | 39.87 / 34.09 / 0.0088 | 0 / MATCH |
| Stock (SkyWater) | `sf_STa53_p53_u551` | 0.551 | 5.525 | no | -0.225 / -0.038 / +1.262 | +0.047 | 171,986 | 291,826 | 15,735 | 74.0 (78.6) | 392 (416) | 40.05 / 33.94 / 0.0087 | 0 / MATCH |
| Stock (SkyWater) | `sf_STa53_p53_u552` | 0.552 | 5.529 | no | -0.229 / -0.134 / +1.241 | +0.030 | 176,713 | 291,308 | 16,276 | 76.1 (81.2) | 404 (430) | 40.89 / 35.24 / 0.009 | 0 / MATCH |
| sky130_faster B2.4 | `sf_B24sched_p49` | 0.550 | 4.943 | no | -0.043 / -0.037 / +1.176 | -0.009 | 251,631 | 371,491 | 18,153 | 123.3 (123.3) | 604 (604) | 63.85 / 59.45 / 0.012 | 0 / MATCH |
| sky130_faster B2.4 | `sf_B24sched_p49_u547` | 0.547 | 4.904 | no | -0.004 / +0.012 / +1.194 | +0.030 | 243,502 | 373,532 | 17,524 | 120.0 (120.0) | 588 (588) | 62.60 / 57.34 / 0.012 | 0 / MATCH |
| sky130_faster B2.4 | `sf_B24sched_p49_u548` | 0.548 | 4.919 | no | -0.019 / +0.097 / +1.239 | +0.035 | 256,617 | 372,654 | 18,350 | 123.9 (123.9) | 607 (607) | 64.33 / 59.58 / 0.012 | 0 / MATCH |
| sky130_faster B2.4 | `sf_B24sched_p49_u549` | 0.549 | 4.914 | no | -0.008 / -0.014 / +1.177 | +0.049 | 255,328 | 372,069 | 18,151 | 124.7 (124.7) | 611 (611) | 64.70 / 60.01 / 0.012 | 0 / MATCH |
| sky130_faster B2.4 | `sf_B24sched_p49_u551` | 0.551 | 4.896 | yes | +0.004 / +0.036 / +1.212 | +0.050 | 247,316 | 370,909 | 17,757 | 120.9 (120.9) | 592 (592) | 62.96 / 57.95 / 0.012 | 0 / MATCH |
| sky130_faster B2.4 | `sf_B24sched_p49_u552` | 0.552 | 4.837 | yes | +0.063 / +0.068 / +1.236 | +0.048 | 246,409 | 370,036 | 17,720 | 120.2 (120.2) | 589 (589) | 62.67 / 57.52 / 0.012 | 0 / MATCH |

#### Power by component (B2.4; means of the trials; the run's own clock, vectorless activity)

| Library | View | Liberty | Internal mW | Switching mW | Leakage mW | Total mW |
|---|---|---|---:|---:|---:|---:|
| Stock (SkyWater) | SS 1.60 V -40 C | physical | 29.12 | 25.76 | 7.2e-06 | 54.88 |
| Stock (SkyWater) | SS 1.60 V -40 C | own | 30.82 | 25.76 | 5.95 | 62.53 |
| Stock (SkyWater) | SS 1.60 V 150 C | physical | 33.96 | 27.34 | 0.083 | 61.39 |
| Stock (SkyWater) | SS 1.60 V 150 C | own | 36.54 | 27.34 | 35.63 | 99.52 |
| Stock (SkyWater) | TT 1.80 V 25 C | physical | 39.45 | 33.49 | 0.0087 | 72.95 |
| Stock (SkyWater) | TT 1.80 V 25 C | own | 44.01 | 33.49 | 0.0018 | 77.50 |
| Stock (SkyWater) | FF 1.95 V -40 C | physical | 45.46 | 38.47 | 0.011 | 83.94 |
| Stock (SkyWater) | FF 1.95 V -40 C | own | 52.49 | 38.47 | 13.52 | 104.48 |
| sky130_faster B2.4 | SS 1.60 V -40 C | physical | 48.62 | 45.28 | 1.9e-05 | 93.89 |
| sky130_faster B2.4 | SS 1.60 V -40 C | own | 48.62 | 45.28 | 1.9e-05 | 93.89 |
| sky130_faster B2.4 | SS 1.60 V 150 C | physical | 54.33 | 48.54 | 0.12 | 103.00 |
| sky130_faster B2.4 | SS 1.60 V 150 C | own | 54.33 | 48.54 | 0.12 | 103.00 |
| sky130_faster B2.4 | TT 1.80 V 25 C | physical | 63.52 | 58.64 | 0.012 | 122.17 |
| sky130_faster B2.4 | TT 1.80 V 25 C | own | 63.52 | 58.64 | 0.012 | 122.17 |
| sky130_faster B2.4 | FF 1.95 V -40 C | physical | 70.79 | 66.90 | 0.014 | 137.70 |
| sky130_faster B2.4 | FF 1.95 V -40 C | own | 70.79 | 66.90 | 0.014 | 137.70 |

</details>

### B2.3's maf32 trials (history)

Until B2.4 the README showed six trials of B2.3 against the same six stock trials, with the same flow: B2's Genus
synthesis at 4.9 ns on B2.2's Liberty (B2.3 has the same timing except and2_2), re-powered with B2.3's physical
Liberty. They used B2.3's layouts of the seven cells re-drawn in B2.4 and B2.2's layout of and2_2 (re-drawn in
B2.3, [below](#and2_2-re-drawn-for-pin-access)); the runs were not repeated with those layouts.

| | Stock (SkyWater) | sky130_faster B2.3 |
|---|---:|---:|
| Target clock period (synthesis and place and route) | 5.3 ns | 4.9 ns |
| Trials / clean | 6 / 0 | 6 / 2 |
| **Achieved period**, best clean trial | - | **4.871 ns** |
| **Achieved period**, best trial | **5.361 ns** | **4.871 ns** |
| Achieved period, mean (min to max) | 5.476 (5.361 to 5.546) ns | 4.924 (4.871 to 4.963) ns |
| Worst setup slack, SS 1.60 V -40 C | -0.175 (-0.246 to -0.061) ns | -0.018 (-0.063 to +0.057) ns |
| Worst setup slack, SS 1.60 V 150 C | -0.079 (-0.189 to +0.004) ns | +0.005 (-0.058 to +0.034) ns |
| Worst setup slack, TT 1.80 V 25 C | +1.279 (+1.216 to +1.341) ns | +1.182 (+1.132 to +1.211) ns |
| Worst hold slack, FF 1.95 V -40 C (the hold view) | +0.038 (+0.019 to +0.051) ns | +0.040 (+0.014 to +0.050) ns |
| Cell area (standard cells without fill and taps) | 171,218 (165,514 to 176,713) um2 | 236,189 (233,921 to 239,234) um2 |
| Core area | 292,603 (291,308 to 293,898) um2 | 369,551 (368,000 to 371,200) um2 |
| Cell instances (without fill and taps) | 15,756 (15,183 to 16,276) | 16,729 (16,628 to 16,862) |
| **Total power, TT, physical Liberty** | **72.9** (69.1 to 76.1) mW | **116.9** (115.7 to 118.9) mW |
| **Energy per cycle, TT, physical Liberty** | **387** (366 to 404) pJ | **573** (567 to 583) pJ |
| Total power, TT, each run's own Liberty | 77.5 (73.3 to 81.2) mW | 136.3 (134.9 to 138.6) mW |
| Energy per cycle, TT, own Liberty | 411 (389 to 430) pJ | 668 (661 to 679) pJ |
| Pegasus DRC / full-chip LVS | all 0 / all MATCH | all 0 / all MATCH |
| Innovus verify_drc / process antenna | 2, 1, 2, 2, 2, 2 / 0, 0, 1, 0, 1, 0 | 1, 2, 1, 2, 2, 2 / 0, 0, 0, 0, 0, 0 |

B2.3 closed timing at 4.871 ns, 9.1 % below the best stock trial (mean 4.924 ns, -10.1 %), with cell area +38 %,
physical power at TT +60 % and energy per cycle +48 %. Its own Liberty (B2.2's power: SkyWater's shipped value x our
cell / SkyWater's cell) gave 136.3 mW; the physical Liberty lowers that by 14 %, all of it internal power (-24 %),
mostly the inflated shipped hidden power of the large NANDs that this library uses in large numbers (nand2_8 -47 %,
nand2_12 -44 %; about 2,800 nand2_8 and 850 nand2_12 instances).

<details><summary>B2.3: per trial, and power by component and corner</summary>

#### Per trial (B2.3)

| Library | Run | Util | Achieved ns | Clean | Setup WNS ns: SS -40 / SS 150 / TT | Hold WNS ns | Cell area um2 | Core area um2 | Instances | Power TT mW: physical (own) | Energy/cycle pJ: physical (own) | Internal / switching / leakage mW, physical | Pegasus / LVS |
|---|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|
| Stock (SkyWater) | `sf_STa53_p53` | 0.550 | 5.361 | no | -0.061 / +0.004 / +1.339 | +0.036 | 165,514 | 292,344 | 15,183 | 69.1 (73.3) | 366 (389) | 37.75 / 31.36 / 0.0084 | 0 / MATCH |
| Stock (SkyWater) | `sf_STa53_p53_u547` | 0.547 | 5.421 | no | -0.121 / -0.019 / +1.341 | +0.048 | 168,967 | 293,898 | 15,541 | 71.0 (75.4) | 376 (399) | 38.59 / 32.37 / 0.0085 | 0 / MATCH |
| Stock (SkyWater) | `sf_STa53_p53_u548` | 0.548 | 5.471 | no | -0.171 / -0.095 / +1.277 | +0.019 | 170,931 | 293,380 | 15,683 | 73.5 (78.0) | 390 (413) | 39.56 / 33.93 / 0.0086 | 0 / MATCH |
| Stock (SkyWater) | `sf_STa53_p53_u549` | 0.549 | 5.546 | no | -0.246 / -0.189 / +1.216 | +0.051 | 173,195 | 292,862 | 16,116 | 74.0 (78.6) | 392 (416) | 39.87 / 34.09 / 0.0088 | 0 / MATCH |
| Stock (SkyWater) | `sf_STa53_p53_u551` | 0.551 | 5.525 | no | -0.225 / -0.038 / +1.262 | +0.047 | 171,986 | 291,826 | 15,735 | 74.0 (78.6) | 392 (416) | 40.05 / 33.94 / 0.0087 | 0 / MATCH |
| Stock (SkyWater) | `sf_STa53_p53_u552` | 0.552 | 5.529 | no | -0.229 / -0.134 / +1.241 | +0.030 | 176,713 | 291,308 | 16,276 | 76.1 (81.2) | 404 (430) | 40.89 / 35.24 / 0.009 | 0 / MATCH |
| sky130_faster B2.3 | `sf_B2sched_p49` | 0.550 | 4.963 | no | -0.063 / +0.018 / +1.147 | +0.044 | 234,848 | 369,163 | 16,819 | 116.8 (135.9) | 572 (666) | 60.80 / 55.97 / 0.011 | 0 / MATCH |
| sky130_faster B2.3 | `sf_B2sched_p49_u547` | 0.547 | 4.900 | yes | +0.000 / +0.034 / +1.209 | +0.014 | 235,034 | 371,200 | 16,654 | 115.7 (134.9) | 567 (661) | 60.04 / 55.67 / 0.011 | 0 / MATCH |
| sky130_faster B2.3 | `sf_B2sched_p49_u548` | 0.548 | 4.871 | yes | +0.057 / +0.029 / +1.211 | +0.048 | 237,254 | 370,618 | 16,753 | 117.5 (136.9) | 576 (671) | 61.07 / 56.42 / 0.011 | 0 / MATCH |
| sky130_faster B2.3 | `sf_B2sched_p49_u549` | 0.549 | 4.958 | no | -0.051 / -0.058 / +1.132 | +0.050 | 239,234 | 369,745 | 16,862 | 118.9 (138.6) | 583 (679) | 61.78 / 57.16 / 0.012 | 0 / MATCH |
| sky130_faster B2.3 | `sf_B2sched_p49_u551` | 0.551 | 4.937 | no | -0.037 / -0.012 / +1.197 | +0.046 | 233,921 | 368,581 | 16,660 | 116.0 (135.4) | 568 (664) | 60.03 / 55.93 / 0.011 | 0 / MATCH |
| sky130_faster B2.3 | `sf_B2sched_p49_u552` | 0.552 | 4.912 | no | -0.012 / +0.022 / +1.195 | +0.036 | 236,846 | 368,000 | 16,628 | 116.6 (136.1) | 571 (667) | 60.61 / 56.00 / 0.011 | 0 / MATCH |

#### Power by component (B2.3; means of the trials; the run's own clock, vectorless activity)

| Library | View | Liberty | Internal mW | Switching mW | Leakage mW | Total mW |
|---|---|---|---:|---:|---:|---:|
| Stock (SkyWater) | SS 1.60 V -40 C | physical | 29.12 | 25.76 | 7.2e-06 | 54.88 |
| Stock (SkyWater) | SS 1.60 V -40 C | own | 30.82 | 25.76 | 5.95 | 62.53 |
| Stock (SkyWater) | SS 1.60 V 150 C | physical | 33.96 | 27.34 | 0.083 | 61.39 |
| Stock (SkyWater) | SS 1.60 V 150 C | own | 36.54 | 27.34 | 35.63 | 99.52 |
| Stock (SkyWater) | TT 1.80 V 25 C | physical | 39.45 | 33.49 | 0.0087 | 72.95 |
| Stock (SkyWater) | TT 1.80 V 25 C | own | 44.01 | 33.49 | 0.0018 | 77.50 |
| Stock (SkyWater) | FF 1.95 V -40 C | physical | 45.46 | 38.47 | 0.011 | 83.94 |
| Stock (SkyWater) | FF 1.95 V -40 C | own | 52.49 | 38.47 | 13.52 | 104.48 |
| sky130_faster B2.3 | SS 1.60 V -40 C | physical | 46.87 | 43.38 | 1.2e-05 | 90.26 |
| sky130_faster B2.3 | SS 1.60 V -40 C | own | 53.27 | 43.38 | 8.97 | 105.62 |
| sky130_faster B2.3 | SS 1.60 V 150 C | physical | 52.26 | 46.52 | 0.12 | 98.90 |
| sky130_faster B2.3 | SS 1.60 V 150 C | own | 64.99 | 46.52 | 50.78 | 162.29 |
| sky130_faster B2.3 | TT 1.80 V 25 C | physical | 60.72 | 56.19 | 0.011 | 116.92 |
| sky130_faster B2.3 | TT 1.80 V 25 C | own | 80.10 | 56.19 | 0.002 | 136.30 |
| sky130_faster B2.3 | FF 1.95 V -40 C | physical | 68.53 | 64.11 | 0.013 | 132.65 |
| sky130_faster B2.3 | FF 1.95 V -40 C | own | 96.51 | 64.11 | 17.76 | 178.38 |

</details>

## How the cells were made and characterized

- **Layouts.** Drawn with this project's layout generator on SkyWater's 0.48 x 3.33 um site grid and footprint (cell
  boundary, rails, n-well and implant edges as stock, so they abut every library cell), streamed to GDS and to
  Virtuoso OpenAccess views. LEF from the Cadence Abstract Generator, with the pin shapes checked against the GDS.
- **Checks on every cell**, with Cadence Pegasus and this kit's decks: DRC in a tapped row (0 of 127 checks), LVS
  MATCH at -40, 25 and 150 C, antenna 0 of 13 checks, abutment against all 392 cells on 13 layers (no conflict),
  inputs on gates only (from the CDL). Innovus place-and-route test blocks of every replaced cell type: Innovus DRC 0,
  Pegasus DRC 0, block LVS MATCH.
- **Extraction.** Quantus 25.1, `extract -type rc_coupled` with the probabilistic field solver (high accuracy, via
  capacitance), at the temperature of each Liberty corner (-40, 25, 100, 150 C), with this kit's `qrcTechFile` and
  layer setup.
- **Timing (since B2.6: absolute).** Spectre 25.1 (`+mt=1`) with the kit's transistor models on the Quantus
  extraction at the corner's temperature, on SkyWater's table grids (input slew x load): delay at 50 %, transition
  20-80 %, setup and hold by pass / fail search, minimum pulse width, `max_capacitance`. Every value of `lib/` is this
  measurement, written as measured: nothing is scaled to SkyWater's shipped tables
  ([What changed in the timing reference](#what-changed-in-the-timing-reference-b26)). SkyWater's other cells carry
  the same measurement of SkyWater's own layouts, from `lib/stock_spectre/`. Input pin capacitance is the settle
  window: the charge drawn from the input from just before its edge until the cell has settled (Miller charge
  included), at the fastest slew and no load, the maximum over the sensitizing states. Up to B2.5 each entry was
  SkyWater's shipped value x (our cell / SkyWater's cell), below 20 ps the difference, so that only the difference
  between the two cells came from simulation.
- **Timing validation.** Independent Spectre runs at sampled table points of every replaced cell and its stock cell, at
  the four flow corners: calibrated delay 0 of 16,887 points off by more than 2 % and 2 ps; calibrated transition 15
  of 16,888 (at most 4.8 % and under 10 ps). Flip-flop setup and hold within 11.1 ps of the rule applied to Spectre's
  pass / fail boundaries.
- **Power (B2.3).** Absolute Spectre measurements on the same extractions, no scaling to SkyWater's numbers. Internal
  energy of every output-pin arc (supply energy over the edge minus leakage, minus C VDD^2 for a rising output,
  written in SkyWater's convention E +- C VDD^2 / 2) and of every input pin at a state where no output switches, on
  a 7 x 7 subset of each table, filled by monotone interpolation (checked against full-grid measurements: largest
  error 0.013 pJ). Leakage per state at the DC operating point. The same for 253 of SkyWater's own cells.
  **Exceptions keep SkyWater's values:** the SS 100 C file (not used by the flow, no 100 C measurement), the
  input-pin energy of XOR / XNOR cells (every input change switches the output, so there is no quiet state to
  measure), and the 91 don't-use cells that were not characterized (latches, scan and asynchronous set / reset
  flip-flops, tristates, clock- and metal-delay cells, fah, decap, and the enable flip-flops edfxtp_1 / edfxbp_1). [release_notes.md](release_notes.md) has the details.

## and2_2 re-drawn for pin access

B2.3 re-draws and2_2 so that routers other than Innovus reach its pins: the internal wire next to the pin landings was
moved and the li1 pins were grown. Legal via positions: A 17 -> 774, B 17 -> 1,272, X 115 -> 1,584 (SkyWater's cell:
544, 1,024, 1,344). Same transistors, size and pins; DRC, LVS and antenna clean. The cost: delay +0.2 to +0.45 % on
average over the Liberty tables (worst entry inside max_transition +3.8 ps), input capacitance A +5.5 to +5.8 %,
B +2.3 to +2.8 %, internal energy +1 to +2.6 %; the cell stays 2.7 to 7.6 % faster than SkyWater's and2_2. B2.3's
maf32 trials (history, above) used the B2.2 layout; the B2.4 trials use this one. Details: [release_notes.md](release_notes.md#and2_2-re-drawn-for-pin-access).

## Seven cells re-drawn for pin access (B2.4)

B2.4 re-draws the seven cells of this project that had a signal pin on li1 with fewer than 100 legal via positions,
so that routers other than Innovus reach every pin in many places: and2_4 (A 17 -> 693), dfxtp_2 and dfxtp_4 (CLK 17 ->
442, D 17 -> 612), mux4_2 (A0 to A3 48 -> 576 to 816, S0 20 -> 1,476), nand2_2 (A 92 -> 644, B 59 -> 1,013), nand4_2
(D 1 -> 232) and xor2_4 (A 88 -> 617). The li1 of those pins grew into free space, or the wiring next to them moved
(xor2_4's A wire 50 nm lower; in the flip-flops the clock connection that ran just above the D pad is now a short met1
strap). Transistors, pin names and pin layers are unchanged. nand4_2 also moved back to SkyWater's 10 sites: its
slowest arc (D to Y rising) was 2 to 5 % slower than SkyWater's at the SS corners in B2.3 and is now faster at every
corner (-4.5 % at SS -40 C, Spectre). Every li1 signal pin of the 34 cells now has at least 126 positions. The
re-characterized Liberty groups stay within -0.01 to +0.15 % of B2.3 in mean delay (nand4_2: -0.3 to -0.7 %, its
largest delay -3.3 % at TT) and gain at most +2.6 % input capacitance (and2_4 A).
In OpenROAD's maf32 test the routing violations at these cells, which lasted 15 iterations of detailed routing with the
B2.3 cells, are gone by iteration 5. B2.4's maf32 trials (history, above) use the B2.4 cells. Details:
[release_notes.md](release_notes.md#sky130_faster-20261201-b24-seven-cells-re-drawn-for-router-pin-access-nand4_2-faster-than-stock-at-every-arc).

## Seventeen cells re-drawn with simpler layouts (B2.5)

B2.5 re-draws seventeen of the eighteen hand-drawn cells (all but inv_4) with simpler layouts: fewer polygons, vertices
and bends of poly and li1, no longer wiring, no new layer, the same transistors, pins and footprints. The common moves:
two contacts instead of three on a p-row junction between two gates (each contact also adds capacitance towards the
gates beside it, which costs more than its resistance gives), poly plates instead of thin bars between gate columns,
plain li1 strips instead of landing pads that gave off-grid via positions only, flush contact pads, inputs on the
routing grid, and in the flip-flops plates on the Q driver and slave gates with plain met1 legs. A re-draw was adopted
if it was simpler and faster in context at five corners (a real driver, the wire, the cell, maf32's median and
90th-percentile loads; SolfEDA extraction and ngspice), or, as a cleanup, at most 0.3 % slower with pin landings and
DRC margin kept. In Spectre on Quantus extractions the seventeen cells are 0 to 2.0 % faster than B2.4 at 60 ps and 5 /
20 fF (nand3_2, nand4_2, and2_2, and2_4 and xor2_2 0.35 to 2.0 %), except the cleanups nand2_8, mux2i_4 (+0.02 to
+0.05 %) and dfxtp_2 (+0.07 to +0.13 %). In chains the nand2_8 cleanup adds up: in ngspice benches of maf32's most
common critical chains (extracted cells, median net loads), three nand2_8 in a row are 0.18 to 0.20 % slower end to
end and mixed nand2_8 / inv_4 chains 0.10 to 0.18 %, the cleanup plus each stage driving the slightly heavier input
pin of the next; chains with nand2_2, and2_4, nand3_2 or dfxtp_4 in them are faster. The cells' input capacitance is
-2.5 to +0.8 %. Details:
[release_notes.md](release_notes.md#sky130_faster-20261202-b25-seventeen-cells-re-drawn-with-simpler-layouts).

## Known limits

- **Liberty:** NLDM tables only. B2.6 removed `lib/ccs/` (SkyWater's CCS-noise data, which no longer matched the
  NLDM tables). Minimum pulse widths were not validated by simulation.
- **Not re-characterized** (keep SkyWater's shipped data, listed in each file's header): the don't-use cells that were
  never characterized by this flow (their timing is SkyWater's, on SkyWater's scale, about 20 % faster than a Spectre
  measurement would give), so a design should keep them don't-use; and the XOR / XNOR input (hidden) power, which
  cannot be sensitized without switching the output.
- **Interpolated points.** The combinational cells characterized from the DC state (SkyWater's cells, nand2_12,
  nand2_16) were simulated on a 7 x 8 subset of each timing table (7 slews, 7 loads plus the first non-zero load);
  the other entries are monotone (PCHIP) interpolation, validated against full-grid runs. Flip-flops use the full grid.
- **Power:** see the exceptions above. The power of the uncharacterized don't-use stock cells is SkyWater's, which is
  on a different (non-physical) scale from the rest; a design that uses them mixes the two.
- **Pin access:** several pins of the replaced cells still have fewer legal via positions than stock (the fewest:
  mux2i_2 Y 126, against 3,018); since B2.4 none has fewer than 126. Electromigration and contact redundancy were not
  assessed; several junctions carry one contact where stock has two or three.
- **Flip-flops:** the hold times of dfxtp_2 and dfxtp_4 are larger than stock (still negative at 60 ps data and
  clock slew); D takes 1.4 to 1.65 times the stock input charge.
- One nominal RC corner. SkyWater's models publish resistance and capacitance corners
  (`models/r+c/res_{high,low}__cap_{high,low}.spice`); QRC corners from them need a full Techgen characterization of
  the capacitance side, which has not been run.
- Quantus applies one temperature law to the contacts on N+ and on P+ diffusion. At 150 C the N+ contact is extracted
  10 % high ([release_notes.md](release_notes.md)).
- No fill deck (SkyWater's density rules for this stack are recommendations only).
- LVS covers MOS devices, the antenna diode and metal shorts; no resistors, capacitors or bipolars.
- Standalone cells report block-level well / implant enclosure results that abut away in rows.
- `sky130_fd_sc_hs__xor3_1` carries a metal-1 change so that its input B can be routed (same devices and nets;
  `docs/patches/cell-fixes.txt`). The merged `gds/sky130_fd_sc_hs.gds` still holds xor3_1 before that change, as in the
  base kit; `gds/cells/` and the LEF have the changed cell.

