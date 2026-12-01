#!/usr/bin/env python3
"""Run every cell generator in python/ and compare its GDS with the release's cell GDS.

  python3 tests/check_generators.py [--out DIR] [--drc] [cell ...]

For each python/<cell>.py: `python python/<cell>.py --out DIR --compare .` (a boolean XOR of every
layer must be empty and the labels, bounding box and top-cell name must match; python/_cells.py), and the
generated CDL against the cell's subcircuit in cdl/sky130_fd_sc_hs.cdl (same ports and the same
transistors, each with its nets, model, W and L). `--drc` also runs SolfEDA's own DRC / LVS check on each cell.

The generators need SolfEDA (python/README.md). When `solfeda` cannot be imported the check prints why and
exits 0 (skipped); set REQUIRE_SOLFEDA=1 to make that a failure.
"""
import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = ROOT / "python"
PREFIX = "sky130_fd_sc_hs__"


def subckt(text, name):
    lines, on = [], False
    for line in text.splitlines():
        t = line.split()
        if t and t[0].lower() == ".subckt" and t[1] == name:
            on = True
        if on:
            lines.append(t)
            if t and t[0].lower() == ".ends":
                break
    if not lines:
        return None
    ports = tuple(lines[0][2:])
    devices = sorted(tuple(t[1:6]) + tuple(sorted(t[6:])) for t in lines[1:] if t and t[0][0] in "Mm")
    return ports, devices


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", help="output folder (default: a temporary folder, removed afterwards)")
    ap.add_argument("--drc", action="store_true")
    ap.add_argument("cells", nargs="*")
    a = ap.parse_args()
    try:
        import solfeda  # noqa: F401
        import klayout.db  # noqa: F401
    except ImportError as e:
        print("generators: SKIPPED, SolfEDA is not installed (%s). See python/README.md." % e)
        sys.exit(1 if os.environ.get("REQUIRE_SOLFEDA") == "1" else 0)
    cells = a.cells or sorted(p.stem for p in PY.glob("[a-z]*.py") if 'main(build, "' in p.read_text())
    tmp = None if a.out else tempfile.TemporaryDirectory(prefix="gen_check_")
    out = Path(a.out or tmp.name)
    library = (ROOT / "cdl/sky130_fd_sc_hs.cdl").read_text()
    failures = 0
    print("| Cell | GDS against release | CDL against release |")
    print("|---|---|---|")
    for cell in cells:
        cmd = [sys.executable, str(PY / (cell + ".py")), "--out", str(out), "--compare", str(ROOT)]
        if a.drc:
            cmd.append("--check")
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=PY)
        lines = (r.stdout + r.stderr).strip().splitlines()
        verdict = next((l for l in lines if " against " in l), lines[-1] if lines else "no output")
        gds_ok = r.returncode == 0 and ": EQUAL" in verdict
        ours = subckt((out / (PREFIX + cell + ".cdl")).read_text(), PREFIX + cell) if gds_ok else None
        ref = subckt(library, PREFIX + cell)
        cdl_ok = ours is not None and ours == ref
        if a.drc:
            drc = next((l for l in lines if l.startswith(("clean", "DRC", "LVS", "markers"))), "")
            verdict += " | " + drc
        failures += not (gds_ok and cdl_ok)
        print("| %s | %s | %s |" % (cell, verdict.split(": ", 1)[-1] if gds_ok else "FAIL: " + " / ".join(lines[-3:]),
                                    "equal (%d transistors)" % len(ours[1]) if cdl_ok else "DIFFERENT"), flush=True)
    print("generators: %d cells, %d failed" % (len(cells), failures))
    if tmp:
        tmp.cleanup()
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
