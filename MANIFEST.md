# MANIFEST

Map of the `arras-energy/arras-commercial` repository. Every tracked file
is covered by one row or glob below; check with
`python3 .github/check_manifest.py`. Update this file in the same PR that
adds, moves, or deletes a file.

## Start here

1. `CLAUDE.md` — conventions and working rules
2. `DESIGN.md` — decisions (group 14 keeps its `arras` numbers)
3. `src/commercial/__init__.py` — package docs, `load()`, the event handlers, the globals
4. `src/commercial/office.py` — the office: ETP model, thermostat, schedule, end uses
5. `src/commercial/_common.py` — shared helpers (the value helpers come from `arras._values`)

## Task index

- Change a class's properties or behavior: the class module (`src/commercial/<class>.py`), its docstring; tests in `src/commercial/_test/test_commercial_<class>.py`; registration and published properties in `test_commercial_module.py`
- Change the loads posted to `powerflow` parents: `src/commercial/ceus.py` (meter `power_X`, `current_X`, `shunt_X`), `src/commercial/parking.py` (load `base_power_X`), and, in `arras-energy/arras`, the `powerflow` classes (decisions 1.2, 14.7, 14.8)
- Change the value helpers (`get_double()`, `set_complex()`, ...) or the local time: in `arras-energy/arras` (`src/arras/_values.py`, `src/arras/_core.py`; decision 1.1)
- Port or change an autotest: `src/commercial/_test/data/` and its `README.md` (players from `make_players.py`); `_test/test_commercial_autotest.py`
- Re-run the validation: `src/commercial/_validate/validate_reference.py`; results in `src/commercial/_validate/README.md`
- Update docs: the docstrings (pdoc), `README.md` (its examples are doctests)
- Update the data dictionary after a class, property, or global changes: `python3 .github/datamodel.py` (writes `DATAMODEL.json` and `DATAMODEL.md`; `REFERENCES` in it names the classes each `object` property refers to, `GROUPS` splits the class diagram)
- Release: `pyproject.toml` version; see the eudoxys-package checklist

## Package

| Path | Purpose | Notes |
|---|---|---|
| `src/commercial/__init__.py` | package docs, `load()`, `classes()`, the event handlers, the globals | pdoc landing page; entry point `commercial:load`; tested by `_test/test_commercial_module.py` |
| `src/commercial/office.py` | `Office`: class `office` | 735 lines; tested by `_test/test_commercial_office.py` |
| `src/commercial/multizone.py` | `Multizone`: class `multizone` | tested by `_test/test_commercial_multizone.py` |
| `src/commercial/ceus.py` | `Ceus`: class `ceus`; the `ceus` globals | tested by `_test/test_commercial_ceus.py` |
| `src/commercial/parking.py` | `Parking`: class `parking` | tested by `_test/test_commercial_parking.py` |
| `src/commercial/solvers.py` | `e2solve()` | tested by `_test/test_commercial_solvers.py` |
| `src/commercial/_common.py` | runner access, messages, catchall messages, object state, flags, globals, `isa()`, local time; value helpers from `arras._values` | private |
| `src/commercial/_base.py` | `CommercialClass`: registration | private |

## Tests and validation

| Path | Purpose | Notes |
|---|---|---|
| `src/commercial/_test/README.md` | how to run the tests, what each checks | |
| `src/commercial/_test/conftest.py` | empty folder and registry reset per test; ignores `data/` | |
| `src/commercial/_test/commercial_helpers.py` | `model()`, `run()`, `copy_data()`, `errors()`, `warnings()`, `player_values()` | |
| `src/commercial/_test/commercial_msgs.py` | event handler module for the message tests | |
| `src/commercial/_test/test_*.py` | tests | fast, no network; `test_commercial_autotest.py` runs the year-long parking autotest; `test_validate_reference.py` runs the validation |
| `src/commercial/_test/data/README.md` | provenance of the autotests, players, outputs, CEUS files, and weather; changes made for `arras` | |
| `src/commercial/_test/data/test_*.glm` | gridlabd autotests ported to `arras` (38 files) | curated |
| `src/commercial/_test/data/*.player` | players replacing the autotests' schedules, and gridlabd's asserted values (`office_*.player`) | from `make_players.py` or gridlabd's autotest folder |
| `src/commercial/_test/data/*.glt` | gridlabd tape files of the autotests | curated |
| `src/commercial/_test/data/make_players.py` | writes the players that replace GLM schedules | run by hand |
| `src/commercial/_test/data/FCZ01_*.csv` | CEUS loadshape files (forecasting climate zone 1, 13 building types) | gridlabd's; 110 kB each; don't read, use `head` |
| `src/commercial/_test/data/test_parking_*reference.csv` | gridlabd's `test_parking` outputs for 2020, hourly | gridlabd-written; 350 to 390 kB; don't read, use `head`; compared by the autotest test and the validation |
| `src/commercial/_test/data/WA-Yakima_Air_Terminal.tmy3` | Yakima TMY3 weather | copy of the `arras-climate`, `arras-residential`, and `arras-generators` file; 1.7 MB; don't read, use `head` |
| `src/commercial/_validate/README.md` | validation: inputs, procedure, results | |
| `src/commercial/_validate/validate_reference.py` | error metrics against gridlabd's parking output and office mass temperature | run by hand and by `_test/test_validate_reference.py` |

## Repository

| Path | Purpose | Notes |
|---|---|---|
| `README.md` | user overview, installation, examples | examples are doctests |
| `CLAUDE.md` | assistant guidance | |
| `DESIGN.md` | package design and decisions | |
| `MANIFEST.md` | this file | |
| `DATAMODEL.json` | data dictionary: globals, classes, published properties, `object` references | generated by `.github/datamodel.py`; use `jq` when large |
| `DATAMODEL.md` | Mermaid class diagrams of the data dictionary | generated by `.github/datamodel.py` |
| `CONTRIBUTING.md` | contributor guide | approved-issue rule |
| `TODO.md` | roadmap | |
| `pyproject.toml` | packaging, entry point, pytest and coverage settings | version here |
| `requirements.txt` | dependencies (`arras`, `arras-climate`, and `arras-powerflow` from GitHub) | |
| `Makefile` | `make docs`, `make test`, `make manifest`, `make datamodel` | |
| `conftest.py` | turns `arras` module installs off in tests | |
| `LICENSE` | MIT | |
| `.gitignore` | | |
| `.gitattributes` | line endings; weather files kept byte for byte | |
| `.github/workflows/validate.yaml` | CI: manifest, data model, pylint, tests, coverage | also weekly; installs `arras-assert`, `arras-climate`, `arras-powerflow`, and `arras-tape` for the autotests |
| `.github/workflows/deploy-pages.yml` | docs and coverage report to GitHub Pages | after Validation on `main` |
| `.github/workflows/approved-issue.yaml` | closes new contributors' PRs without an approved issue | `workflow_run` after the trigger below; runs from `main` |
| `.github/workflows/approved-issue-trigger.yaml` | starts the approved-issue check for each opened, reopened, or edited PR | `pull_request`, read-only, runs no PR code |
| `.github/workflows/assign-issues.yaml` | assigns unassigned issues | |
| `.github/check_manifest.py` | checks this file | |
| `.github/datamodel.py` | writes `DATAMODEL.json` and `DATAMODEL.md` from the registered classes; `--check` reports them out of date | run by hand and by CI (`--check`); only `REFERENCES` and `GROUPS` are module-specific |

## Don't read

`docs/` (generated), `htmlcov/`, `.venv/`, `*.egg-info/`, `src/commercial/_test/data/WA-Yakima_Air_Terminal.tmy3`, `FCZ01_*.csv`, and `test_parking_*reference.csv` in full, `src/commercial/office.py` in full unless the task is in it.
