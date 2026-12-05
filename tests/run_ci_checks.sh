#!/usr/bin/env bash
# Tool-free checks of the library and the repository (no Cadence tools, no SPICE models).
# usage: bash tests/run_ci_checks.sh [step ...]
#   steps: manifest views gds links digest scrub syntax generators      (default: all)
# Needs python3 with gdstk (gds step only; tests/requirements.txt) and, for the Tcl syntax check, tclsh.
# The generators step needs SolfEDA (python/README.md); without it the step reports SKIPPED and passes.
set -euo pipefail
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
REPO=$(cd "$HERE/.." && pwd)
cd "$REPO"
PYTHON=${PYTHON:-python3}
export PYTHONPYCACHEPREFIX=${PYTHONPYCACHEPREFIX:-$(mktemp -d "${TMPDIR:-/tmp}/ci_pycache.XXXXXX")}
T0=$SECONDS
step() { echo; echo "=== $1"; STEP_T=$SECONDS; }
done_() { echo "--- $1: ok ($((SECONDS - STEP_T)) s)"; }

step_manifest() { step "MANIFEST.sha256"; sha256sum --quiet -c MANIFEST.sha256 && $PYTHON tests/check_release.py manifest; done_ manifest; }
step_views() { step "Liberty, LEF, CDL, OA views"; $PYTHON tests/check_release.py liberty lef cdl oa; done_ views; }
step_gds() { step "GDS against LEF sizes and the cell list"; $PYTHON tests/check_release.py gds; done_ gds; }
step_links() { step "Markdown links and images"; $PYTHON tests/check_release.py links; done_ links; }
step_digest() { step "Liberty timing and non-power content against release B2.6; Spectre note per cell"; $PYTHON tests/check_release.py digest; done_ digest; }
step_scrub() { step "scrub: no machine paths, addresses, host or user names"; $PYTHON tests/check_scrub.py; done_ scrub; }
step_syntax() {
  step "syntax: py_compile, bash -n, Tcl"
  git ls-files '*.py' | xargs -r $PYTHON -m py_compile
  echo "py_compile: $(git ls-files '*.py' | wc -l) files"
  git ls-files '*.sh' | while IFS= read -r f; do bash -n "$f"; done
  echo "bash -n: $(git ls-files '*.sh' | wc -l) files"
  if command -v tclsh >/dev/null; then
    git ls-files '*.tcl' | while IFS= read -r f; do
      echo "if {![info complete [read [open {$f}]]]} {puts {incomplete: $f}; exit 1}" | tclsh; done
    echo "tclsh info complete: $(git ls-files '*.tcl' | wc -l) files"
  else echo "tclsh not found: Tcl check skipped"; fi
  done_ syntax
}
step_generators() { step "cell generators (python/) against the library GDS and CDL"; $PYTHON tests/check_generators.py; done_ generators; }

steps=("$@"); [ ${#steps[@]} -gt 0 ] || steps=(manifest views gds links digest scrub syntax generators)
for s in "${steps[@]}"; do "step_$s"; done
echo; echo "ALL CHECKS PASSED (${#steps[@]} steps, $((SECONDS - T0)) s)"
