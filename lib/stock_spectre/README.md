# sky130_fd_sc_hs stock cells: Spectre-characterized Liberty (stock reference)

Liberty files for the SkyWater sky130_fd_sc_hs standard cells as shipped (stock layouts), re-characterized
with Cadence Spectre on Quantus extractions of the stock layouts. Built 2026-12-05.

## Files

| File | Corner |
|---|---|
| sky130_fd_sc_hs__tt_025C_1v80_ccsnoise.lib.gz | TT, 25 C, 1.80 V |
| sky130_fd_sc_hs__ss_n40C_1v60_ccsnoise.lib.gz | SS, -40 C, 1.60 V |
| sky130_fd_sc_hs__ss_150C_1v60.lib.gz | SS, 150 C, 1.60 V |
| sky130_fd_sc_hs__ff_n40C_1v95_ccsnoise.lib.gz | FF, -40 C, 1.95 V |
| sky130_fd_sc_hs__ss_100C_1v60.lib.gz | SS, 100 C, 1.60 V |

Each `.lib.gz` has a `<name>.report.json` file next to it. It holds a summary and, for each cell, notes on where every
measurement came from. `MANIFEST.sha256` covers every file in this folder except itself.

## Cell coverage (every corner)

- 376 cells in total, the same cell set as the shipped Liberty files.
- 287 cells are characterized with Spectre:
  - the 285 flow-usable cells;
  - the enable flip-flops edfxtp_1 and edfxbp_1.
- 89 cells keep SkyWater's shipped data. These are the cells that are `dont_use` in the flow:
  - latches;
  - scan, set and reset flip-flops;
  - tri-states;
  - delay cells;
  - clock gates;
  - fah cells;
  - decap cells.
- The library header lists these 89 cells. Their per-cell notes say "not characterized".

## Method

### Extraction and simulation

- **Netlists:** Quantus field-solver extraction of each stock layout at the corner temperature, LVS-clean with Pegasus.
- **Simulation:** Spectre 25.1 with `+mt=1`, using the SkyWater corner models.

### Timing

Delay is measured at 50 %. Transition is measured from 20 % to 80 %.

- **Combinational cells:**
  - Each input edge starts from the DC state.
  - Timing groups without a `when` condition take the worst case over the sensitizing side-input states (at most 4 are sampled).
  - The measured points are a 7 x 8 subset of the shipped grid. The rest of the table is filled by monotone PCHIP interpolation.
- **Flip-flops:**
  - CLK->Q is measured on the full shipped grid.
  - Setup and hold are found by 2 ps bisection. The criterion is a 10 % CLK->Q pushout.
- **Enable flip-flops:**
  - CLK->Q and the D constraints are measured with DE tied to 1.
  - The DE constraints are measured for both stored states. The larger offset is kept.
- **min_pulse_width:** measured with a 0.1 ns clock transition. 0.1668 ns (the full-swing length of that ramp) is the shortest pulse the bench can make, so a value of 0.1668 means the cell still captures at the shortest testable pulse.

### Pin capacitance: SETTLE window

- Pin capacitance is the input charge from 0.25 ns to the settled end of the timing transient. Miller charge is included.
- It is measured at the index_1[0] slew and zero load.
- It is the maximum over the sensitizing states.
- Rise and fall are measured separately; `capacitance` is their mean.
- For flip-flops, the CLK charge is taken over the clock-high phase. The D and DE charges are each taken over that pin's own edge window.
- This is the same window as the SolfEDA `settle` definition.

### Power

- **Internal energy:** measured on a 7 x 7 subset (slew x load up to max_capacitance), then filled by PCHIP interpolation. Input-pin (hidden) energy is measured where no output changes.
- **Leakage:** the DC operating point for each `when` state, with gmin = iabstol = 1e-18.
- **Unchanged from the shipped files:**
  - the ccsnoise groups;
  - the shipped data of any power group whose measurement failed (for example, xor/xnor hidden power). These groups are listed in report.json.

## Known differences from the shipped Liberty

- The enable flip-flops' DE setup and hold are much smaller than the shipped tables. The shipped tables reach about 3 ns setup and 2.5 ns hold at large slew.
- CLK->Q and D constraints are about 1.25-1.4x the shipped values.
- Pin capacitances are larger than the shipped values, because the settle window includes the Miller charge.
- The 4 flow corners match the earlier build of these cells exactly for the 285 flow cells. Only comments differ.

In this release the per-cell comments name the power measurement in words instead of by its script; every value is that of the delivered files.
