# Changelog

Full notes, with every measured value: [docs/release_notes.md](docs/release_notes.md).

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
