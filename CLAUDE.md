# CLAUDE.md

Guidance for Claude when working in the `arras-energy/arras-commercial`
repository. General package conventions are in the `eudoxys-package` skill
([eudoxys/claude](https://github.com/eudoxys/claude)) and in `arras`'s
`DESIGN.md`; this file records only what is specific to this package.

## What this is

The gridlabd `commercial` module for the `arras` engine, as its own
distribution (`arras-commercial`, top-level package `commercial`,
`arras.modules` entry point `commercial`). Python 3.12 only, alpha.
Input: models that load `module commercial;`, with offices (weather from
`climate` objects), multizones between offices, `ceus` objects on
`powerflow` meters with the CEUS loadshape files they read, and `parking`
objects on `powerflow` loads; output: office temperatures, HVAC modes and
loads, end-use loads, and building and parking loads in the objects'
properties at each time step of an `arras.runner.Runner` simulation, the
loads posted to the parent meters and loads, and error and warning lines.
`arras` installs this package on demand when a model loads the module
(`arras` decision 6.17).

- Docs site: https://arras-energy.github.io/arras-commercial (pdoc from docstrings)
- Maintainer: David P. Chassin
- No CLI; the `arras` command runs models that use the module.

## Where things are

- `MANIFEST.md`: map of every file, a task index, and what not to read.
  Read it first instead of listing folders.
- `DESIGN.md`: numbered decisions. Group 14 keeps its `arras` numbers
  (14.1 to 14.10), so "decision 14.7" in code means the same here and in
  `arras`. Group 1 is this distribution. Follow the decisions; ask before
  departing from one.

Depends on `arras` (`arras-energy/arras`): the public modules
`arras.model`, `module`, `oclass`, `runner`, `folders`, `exceptions`,
`exitcodes`, two private ones kept for the module packages:
`arras._core` (local time) and `arras._values` (property value helpers).
For objects of `powerflow` classes it uses `powerflow._common.isa()` from
`arras-powerflow` (`arras-energy/arras-powerflow`), which `arras`
installs for the models that load `powerflow`.

## Core conventions

- One module per class (`office.py`, `ceus.py`, ...), each with one
  public class whose `NAME` is the gridlabd class name; registration in
  `_base.py`; messages, state, flags, and globals in `_common.py`.
- `commercial._common` imports the value helpers from `arras._values`;
  don't copy them here: `arras`'s other module packages use the same code.
- Behavior comes from the class event handlers `python:commercial.EVENT`
  (14.1); C++ members that are not published live in a per-model object
  state (`_common.object_state()`), not in the model.
- `office` runs gridlabd's `plc()` before its bottom-up sync and keeps its
  own clock (14.2).
- Behavior is reproduced against gridlabd; quirks are kept or fixed as
  14.3 to 14.8 list. A change in a value is a difference from gridlabd:
  list it in the module docstring's numbered "Differences from gridlabd",
  and re-run the validation.
- Errors raise `CommercialError` (an `arras.exceptions.ArrasException`);
  gridlabd's error messages are reproduced word for word.
- `ceus` and `parking` write their `powerflow` parents' load properties
  (14.7, 14.8); keep the property names, or change `arras-powerflow`
  with them.

## Build, test, docs

```bash
python3.12 -m venv .venv && . .venv/bin/activate
pip install --upgrade pip && pip install -e . pytest pytest-cov
pip install --no-deps "arras-assert @ git+https://github.com/arras-energy/arras-assert" \
    "arras-climate @ git+https://github.com/arras-energy/arras-climate" \
    "arras-powerflow @ git+https://github.com/arras-energy/arras-powerflow" \
    "arras-tape @ git+https://github.com/arras-energy/arras-tape"
pytest --cov
python3 src/commercial/_validate/validate_reference.py
python3 .github/check_manifest.py
make docs
```

`pip install -e .` installs `arras` from its `main` unless one is
installed, and replaces an editable `arras` with `main` when it resolves
the requirement anew; to test against an `arras` working copy, install it
first (`pip install -e ../arras`) and then this package with
`pip install --no-deps -e .`. Tests take about three minutes (most of it
the year-long parking autotest, run once by the autotest test and once
by the validation test), need no network, and turn `arras` module
installs off (`conftest.py`). The validation takes about 25 seconds.
CI installs non-editable and also runs weekly, because `arras` `main`
changes without a push here.

## Known rough edges (don't "fix" silently; mention or ask)

- gridlabd quirks kept on purpose, each with an open issue: `Qi` adds kW
  as Btu/h (#1), `hvac.energy` has no time factor (#2), the HVAC load is
  divided by 1000 (#3), `multizone` has no effect on the offices (#4),
  occupancy lags a sync and holidays are unused (#5), published values
  never computed (#6), `e2solve()`'s convergence check (#7), `ceus`
  sensitivities (#8), `parking` phases (#9).
- `ceus` and `parking` follow gridlabd's documentation where its code
  disagrees (14.6, 14.8); the parking validation therefore uses the
  threshold gridlabd's comparison amounts to (53.8196 W/m^2).
- A swing meter measures 0 for its own loads
  (arras-energy/arras-powerflow#3), so the parking meter's gridlabd output
  is not compared.
- The ported autotests are changed for `arras` (IANA zones, `starttime`,
  `#set stoptime` in the clock block, players for schedules, the swing
  parking meter, month-long CEUS runs); the list is in
  `src/commercial/_test/data/README.md`. `_opt` autotests are run without
  a check, except the economizer test (14.10).
- `src/commercial/_test/data/WA-Yakima_Air_Terminal.tmy3` is a copy of
  the file in `arras-climate`, `arras-residential`, and `arras`'s
  `src/generators/_test/data/`; update the copies together.

## Working rules

- Don't commit generated output (`docs/`, `htmlcov/`, `.coverage`, files
  the tests write).
- `src/commercial/_test/data/` is curated: ported gridlabd autotests,
  gridlabd players and outputs, and CEUS files, with the changes and
  provenance in its README; its players are written by `make_players.py`.
- When a class, property, or output changes: update the module docstring
  and its example output, the package docstring, the README, `DESIGN.md`,
  and, if values move, the validation results in `_validate/README.md`.
- Update `MANIFEST.md` when adding, moving, or deleting files.
- A change that needs a change in `arras` (the value helpers,
  `arras._core`) goes to `arras` first, and one that needs a change in
  `powerflow` (its load properties or `isa()`) goes to `arras-powerflow`
  first; this repository's CI uses `arras` `main` and `arras-powerflow`
  `main`.
