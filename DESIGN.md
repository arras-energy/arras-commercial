# arras-energy/arras-commercial — package design (draft 2)

Status: decisions 14.1 to 14.10 agreed for the `commercial` package in
`arras-energy/arras` (arras-energy/arras#63), 2026-11-27/28, and moved here
with the package (arras-energy/arras#99); package decisions (group 1)
recorded 2026-11-28.
1.2 and 1.3 edited for `arras` decision 1.17 rescinded: `arras-climate` and `arras-powerflow` are dependencies (arras-energy/arras#132), 2026-12-03.

## Purpose

`arras-commercial` is the gridlabd `commercial` module for the `arras`
engine of Arras Energy (HiPAS GridLAB-D), as a distribution of its own. It
provides the top-level package `commercial`, which registers the four
classes of gridlabd's `module/commercial` (`office`, `multizone`, `ceus`,
`parking`) and the `commercial::` globals when a model loads the module
(`module commercial;`), and gives their objects the behavior of
gridlabd's module in `arras.runner.Runner` simulations: single-zone
offices modeled with the equivalent thermal parameter (ETP) model, their
HVAC thermostats, lights, plugs, and occupancy; heat transfer between two
offices; building loads built from California Commercial End-Use Survey
(CEUS) loadshapes on `powerflow` meters; and parking structures on
`powerflow` loads, with the weather of `arras-climate`'s `climate`
objects.

Excluded: the `arras` engine itself (models, classes, units, folders, the
runner), which is in
[arras-energy/arras](https://github.com/arras-energy/arras), with the
property value helpers (`arras._values`, `arras` decision 1.18) and the
core helpers (`arras._core`, `arras` decision 1.16) that the other module
packages use too; the `powerflow` meters and loads that `ceus` and
`parking` post to, and `powerflow._common.isa()` (`powerflow`, in
[arras-energy/arras-powerflow](https://github.com/arras-energy/arras-powerflow));
and the weather (`climate`, in
[arras-energy/arras-climate](https://github.com/arras-energy/arras-climate)).
Not modeled: gridlabd's `hvac` class (not registered by gridlabd either,
14.1) and deltamode. The quirks kept from gridlabd are each open for a
decision (#1 to #9).

Reference version: gridlabd `master` at 076e78a (2026-08-16). Every
"Differences from gridlabd" section in the module docstrings is stated
against that commit.

## Decisions settled

Decisions are numbered `MAJOR.MINOR`, as in `arras`. Group 14 keeps the
numbers it had in `arras/DESIGN.md`, so citations of "decision 14.7" in
the code and documentation of both repositories name the same decision;
group 1 holds the decisions about this distribution. Numbers are
permanent: a new decision takes the next minor number in its group, and a
reversed decision is edited in place with the date noted rather than
deleted. The package docstrings cite `arras` decisions as "`arras`
decision N".

### 1. Package

| # | Decision |
|---|---|
| 1.1 | The distribution `arras-commercial`, in the repository `arras-energy/arras-commercial`, holds the top-level package `commercial` in `src/commercial/` and registers it as the `arras.modules` entry point `commercial = "commercial:load"` (`arras` decisions 1.13, 1.14). It depends on `arras` only (`arras @ git+https://github.com/arras-energy/arras`, in `requirements.txt`); it uses no third-party package directly. Besides the public `arras` modules (`exceptions`, `exitcodes`, `folders`, `model`, `module`, `oclass`, `runner`), it imports two private ones that `arras` keeps for the module packages: `arras._core` (local time, `arras` decision 1.16) and `arras._values` (the property value helpers, `arras` decision 1.18). |
| 1.2 | `arras` installs the distribution when a model loads `commercial` and no installed package provides it (`arras.model.install_module()`, `arras` decision 6.17); users may install it ahead of time with `pip`. Nothing in this package installs other packages. `arras` does not import this package. `ceus` and `parking` couple to `powerflow` (`arras-powerflow`) through the model: a `ceus` object writes its parent meter's `power_X`, `current_X`, and `shunt_X` and reads its voltages (14.7), a `parking` object writes its parent load's `base_power_X` (14.8), and `commercial._common.isa()` asks `powerflow._common.isa()` about objects of `powerflow` classes, importing it only for those objects. A change to those properties or to that function goes with a change here. The package imports `powerflow` (`arras-powerflow`) for objects of `powerflow` classes and `climate` (`arras-climate`) for models that have climate objects, so both are dependencies, listed in `requirements.txt` (`arras-powerflow` brings `arras-pypower`, numpy, and scipy); `pip` and `arras` (`install_module()`, `arras` decision 6.17) install them with this package. (edited 2026-12-03: they were not dependencies under `arras` decision 1.17, rescinded by arras-energy/arras#132) The helpers this package shares with `arras`'s packages are in `arras` (1.1), so a change to them is made there. |
| 1.3 | Tests are fast and self-contained: no network, no credentials, no gridlabd install; the suite finishes in about three minutes (most of it the year-long parking autotest, run by the autotest test and again by the validation). The repository `conftest.py` turns `arras` module installs off. Coverage is reported but has no threshold. The README examples and the module docstring examples run as doctests. The ported autotests load `module assert;`, `module climate;`, `module powerflow;`, and `module tape;`, so `arras-assert`, `arras-climate`, `arras-powerflow`, and `arras-tape` are test dependencies; `arras-climate` and `arras-powerflow` are also dependencies, listed in `requirements.txt` (1.2, arras-energy/arras#132), and the others are not; CI installs them with `--no-deps` except `arras-powerflow`, which is installed with its dependencies (`numpy`, `scipy`, `arras-pypower`), which `arras` no longer provides (arras-energy/arras#131). (Edited 2026-12-03: `arras-powerflow` with its dependencies.) |
| 1.4 | Python 3.12 only (`requires-python = "== 3.12.*"`), as `arras`. CI pins `ubuntu-24.04` and Python 3.12, installs the package non-editable (with `arras` from its `main`), checks `MANIFEST.md`, runs pylint (informational) and the tests with coverage, and runs weekly as well, because `arras` changes without a push here. |
| 1.5 | Documentation is pdoc from the docstrings, published with the coverage report at https://arras-energy.github.io/arras-commercial after Validation passes on `main`. The docstring style is `arras`'s (decision 1.7 there): Syntax, a spec-style Description, Examples with real output, Caveats, Differences from gridlabd, References. |
| 1.6 | Validation compares the package's results with two references that gridlabd produced (`src/commercial/_validate/validate_reference.py`): the lighting, ventilation, charger, and total power of gridlabd's `test_parking` autotest for every hour of 2020, with the nightlight threshold that gridlabd's comparison amounts to (14.8), within the 0.5 W of the recorders' `%.0lf` format; and the office mass temperature of gridlabd's `test_commercial_mass_temperature_opt` autotest each second, within the autotest's `within .0001` degF. The results are recorded in `src/commercial/_validate/README.md`, and a test runs every case, so a value that moves outside its tolerance shows up as a test failure. There is no threshold other than these tolerances. |
| 1.7 | The package moved from `arras` (`src/commercial/` at `arras` commit dd59d54, 2026-11-28, arras-energy/arras#99) without its git history, which stays in `arras`. The code moved unchanged, except the citations of `arras` decisions in `_common.py` and `ceus.py`, which now name `arras`. The Yakima TMY3 weather file that the tests read from `arras`'s `src/generators/_test/data/` is copied, unchanged, to `src/commercial/_test/data/` (provenance in its `README.md`), and `commercial_helpers.py` copies it with the rest of the data; the doctest tests of `_test/test_commercial_module.py`, the validation, and its test are new. The open `arras` issues specific to the package (arras-energy/arras#76 to #84) moved here as #1 to #9. |
| 1.8 | The data dictionary of the module's classes is generated, not written: `.github/datamodel.py` loads the module named by the `arras.modules` entry point into an empty `arras.model.Model` and writes `DATAMODEL.json` (the module globals and, for each class in registration order, its parent, Python class, summary from its module docstring, pass configuration, TRL, event handlers, and published properties with type, unit, keywords, access, flags, default, description, and, for `object` properties, the classes referred to) and `DATAMODEL.md` (Mermaid class diagrams: an overview of inheritance and references, then the classes with their properties, split by `GROUPS` when a diagram would exceed Mermaid's default 50,000-character limit). gridlabd does not publish the class an `object` property refers to, so `REFERENCES` in the script lists it for every `object` property (`module:class` for another module's class, an empty list for any object); the script fails when an `object` property has no entry, an entry names no `object` property, or a diagram is too large. A default under the user's home folder is written with `~`, so that the files do not depend on the machine that writes them. CI runs it with `--check`, which fails when either file differs from what the script writes, so a class change is merged with its data dictionary. Only `REFERENCES` and `GROUPS` are specific to a module; the rest of the script is the same in every module repository (arras-energy/arras-commercial#12, from arras-energy/arras-module-template#1). |

### 14. The `commercial` module

Inside this group, numbers of other groups are decisions of `arras`, as
they were when the group was written; they are written "`arras` decision
N" below. No decision was changed by the move (1.7); the paths
`src/commercial/...` are the same in both repositories.

| # | Decision |
|---|---|
| 14.1 | The package ports gridlabd's `module/commercial` (2026-11-27): the classes `office`, `multizone`, `ceus`, and `parking`, in registration order, with their properties, units, keywords, the values their `create()` functions set (as property defaults), pass configurations, and readiness levels, and the globals of `init.cpp` and the `ceus` and `parking` constructors in creation order. gridlabd's `hvac` class is not ported: its source has no registration, so gridlabd does not publish it either. Behavior is in class event handlers (`commercial.init`, `precommit`, `presync`, `sync`), as for `powerflow` (`arras-powerflow` decision 12.2), with the C++ members that are not published kept in a per-model state (`commercial._common.object_state()`). |
| 14.2 | `office` calls gridlabd's class `plc()` (the thermostat) at the start of its bottom-up sync handler, as gridlabd's core calls a class `plc()` before `sync` on the bottom-up pass when the object has no external PLC (`_object_sync()`); a thrown error writes `T_CATCHALL()`'s `plc_office` message, the sync still runs, and the step fails (`TS_INVALID`), as in the core. The office keeps its own clock (the time of its last bottom-up sync), as gridlabd sets an object's clock after its last pass, so the iterations of a time step do not advance its thermal state again (the runner sets objects' clocks only at commit). |
| 14.3 | `office`'s occupancy schedule is read as the comment in `office.cpp` documents it (`arras` decision 1.3: the comment is the only documentation; `docs/Module/Commercial/Office.md` is a stub): `DAYS HOURS` entries separated by `;`, each a comma-separated list of numbers, ranges `a-b` (both ends included), or `*`. Fixed and listed (`arras` decision 1.4): gridlabd's parser reads numbers of two or more digits wrongly (`next += next*10+digit`), starts single numbers, lists, and `*` out of bounds, and carries an entry's days and hours into the next. Kept (`arras` decision 1.2): the occupancy is the schedule's at the previous sync time (gridlabd's presync reads `t0`), `Qi` adds the kW heat gains as Btu/h (the `Qi` autotest checks it), `hvac.energy` adds the HVAC load at each sync without a time factor, `Qz` does not enter the thermal model, and the published totals and efficiencies that gridlabd never computes stay 0. |
| 14.4 | `office`'s `glazing` (gridlabd: a 9-element array at the address of `glazing.horizontal`) is a `double` reconciled with `glazing.horizontal` at initialization in the order the object set them, as `powerflow` does for properties that share an address (`arras-powerflow` decisions 12.17, 12.22). The office takes its outdoor temperature and nine solar fluxes from the first `climate` object, as gridlabd's static find list does (with its warning `house: N climates found, using first one defined`); gridlabd's `gl_set_dependent()` call there changes no rank (it raises the office to the climate's rank only when the climate's rank is higher, which its condition excludes), so it is not reproduced. |
| 14.5 | `multizone` raises both offices' `rank` headers above its own at initialization (gridlabd `gl_set_rank()`, with their parents), so that it syncs before them on the bottom-up pass; the runner computes ranks after initialization, so header changes made by init handlers take effect. Kept (`arras` decision 1.2): it subtracts `dQ*(t1-t0)` from one office and adds `dQ` to the other. Fixed and listed (`arras` decision 1.4): an object whose zones are missing or not offices writes gridlabd's errors (the run ends with `RUNERR`) and does nothing (gridlabd dereferences the missing object). |
| 14.6 | `ceus` follows `docs/Module/Commercial/CEUS.md` where its code disagrees (`arras` decision 1.3), listed (`arras` decision 1.4): a composition applies to its own end use (gridlabd's `add_component()` stores the file, so every composition applies to every end use and its sensitivities are added once per end use); the per-phase share divides the load by 3 once (gridlabd: twice), so real fractions summing to 1 give the loadshape's power; a sensitivity's variable is held in its domain whatever the slope's sign; the occupancy term `Oh` is accepted with gridlabd's `O`. |
| 14.7 | `ceus` gives its parent meter the ZIP parts in the node's units at the meter's nominal voltage `Vn` (`power_X += Sp`, `current_X += conj(Si/Vn_X)` with the phase's nominal angle, `shunt_X += conj(Sz)/Vn^2`, the conventions of `powerflow.solver.Network.add_wye_load()`), and computes `total_power_X` with `|V_X|/Vn`. gridlabd adds the current part's power to `current_X`, `1/(Zr+jZi)` of the impedance part's power to `shunt_X` (`nan` without an impedance part), and uses the complex ratio `V_X/Vn`, which turns the powers of phases B and C; its own `total_power_X` formula treats the parts as powers, which the port follows. Kept: the object clears its parent's load accumulators in presync, as gridlabd does. Files and compositions (gridlabd: `filename` and `composition` load methods) are read at initialization from the `method` property values (`arras` decision 6.16; repeated `composition` values are joined by `,`, which is how gridlabd's method splits them), so their errors fail the initialization (`INIERR`) instead of the load. Each file is read once per model. |
| 14.8 | `parking` follows `docs/Module/Commercial/Parking.md` (`arras` decision 1.3), listed (`arras` decision 1.4): `solar_global` is converted to the unit of `nightlight_threshold` (W/m^2) before the comparison (gridlabd compares the numbers of W/sf and W/m^2), and without weather the lights are on from 6pm to 6am (gridlabd: until 7am). It writes the parent load's `base_power_X` in precommit, before the synchronization passes, as gridlabd does. |
| 14.9 | The `commercial::default_nominal_voltage_A` ... `_C` globals are `char256` text (gridlabd: `complex`), as `powerflow`'s complex globals are (`arras-powerflow` decision 12.8). |
| 14.10 | The tests port every gridlabd autotest in `module/commercial/autotest/` (38 GLM files) to `src/commercial/_test/data/`, with the changes listed in its `README.md`: IANA time zones placed before the clock times, `timestamp` renamed `starttime`, `#set stoptime` moved into the clock block (`arras` reads a `#set stoptime` value in UTC), GLM schedules replaced by players written by `make_players.py` (`arras` does not evaluate schedules, arras-energy/arras#29), the parking meter made the swing bus (`powerflow` needs one, `arras-powerflow` decision 12.8), and the CEUS runs shortened to a month. `_err` tests must fail with gridlabd's message, the others must succeed, and the `_opt` tests (gridlabd does not check them; several assert values that gridlabd's own code does not give, and two do not load) are run without a check, except the economizer test, which passes. The parking run matches gridlabd's reference output (the autotest's CSV files) for every hour of 2020 when the threshold is set to the value gridlabd's comparison amounts to; the office's mass temperature follows the autotest's gridlabd values each second. |

## Conventions inherited

From `arras` ([DESIGN.md](https://github.com/arras-energy/arras/blob/main/DESIGN.md),
"Conventions inherited"), and through it the Eudoxys package guidelines
([eudoxys/claude](https://github.com/eudoxys/claude), `skills/eudoxys-package`):

- `src/` layout with the tests in `src/commercial/_test/` and their data
  in `src/commercial/_test/data/`, each with a README (`arras` decision
  1.11);
- one module per class with one public class; private helpers start
  with `_`;
- behavior from class event handlers `python:commercial.EVENT` (`arras`
  decisions 1.13, 2.6); messages through `Runner.current()`;
- exceptions derived from `arras.exceptions.ArrasException`
  (`CommercialError`), arguments checked early;
- "Differences from gridlabd" numbered in each module docstring with the
  reference commit (`arras` decision 1.4);
- pinned runner and Python in CI; pylint informational; coverage
  informational;
- one concern per PR, each PR referencing an approved issue
  (`CONTRIBUTING.md`); every issue assigned (`assign-issues.yaml`).

Departures from the Eudoxys guidelines, as in `arras`: the `src/` layout,
the documentation at `arras-energy.github.io` rather than `eudoxys.com`,
and no `"eudoxys"` keyword (not a Eudoxys package; not installed with
`epm`).

## Module layout

```
src/commercial/    gridlabd commercial module (group 14), entry point commercial:load
  __init__.py      package docs; load(model), classes(), event handlers (init, precommit, presync, sync), GLOBALS
  office.py        Office: class office (ETP thermal model, plc() thermostat, schedule, end uses)
  multizone.py     Multizone: class multizone; set_rank()
  ceus.py          Ceus: class ceus (CEUS files, compositions, sensitivities, meter loads); ceus GLOBALS
  parking.py       Parking: class parking
  solvers.py       e2solve()
  _common.py       constants, runner access, messages, catchall messages, object state, local time; the value helpers of arras._values
  _base.py         CommercialClass: registration
  _test/           pytest tests; conftest.py (registry reset); commercial_helpers.py; commercial_msgs.py (message test handler)
    data/          gridlabd commercial autotests ported to arras and their files, make_players.py, the Yakima TMY3 file
  _validate/       results compared with gridlabd's parking output and office mass temperature (1.6)
```

Dependencies on `arras` and the other module distributions:

```mermaid
graph LR
  commercial --> arras.model
  commercial --> arras.module
  commercial --> arras.oclass
  commercial --> arras.runner
  commercial --> arras.folders
  commercial --> arras.exceptions
  commercial --> arras.exitcodes
  commercial --> arras._core
  commercial --> arras._values
  commercial -.-> powerflow
  commercial -.-> climate
```

`powerflow` (`arras-powerflow`) is imported only for objects of `powerflow`
classes, and `climate` (`arras-climate`) only for models with climate
objects (1.2).

## Contracts

| function | called by | does |
|---|---|---|
| `load(model)` | `arras.model.Model.load_module("commercial")` (entry point) | loads the module in `Module.registry`; registers the four classes (once per process); creates the `commercial::` globals in the model |
| `init`, `precommit`, `presync`, `sync` `(name, t)` | the event handlers of the classes | the object behavior of each class (14.1); raise `CommercialError` outside a run |
| `classes()` | users | the registered classes of module `commercial`, in registration order |
| `solvers.e2solve()` | `office` | the time at which a sum of two exponentials reaches a value (gridlabd `e2solve()`) |

## Data sources and method

| output | source |
|---|---|
| office air and mass temperatures, HVAC mode and loads | the ETP model and thermostat of gridlabd's `office` (14.2, 14.3), with the weather of the first `climate` object, or 59 degF and no sun (14.4) |
| office end-use loads and heat gains | the lights, plugs, and occupancy schedule of the office (14.3) |
| heat transfer between offices | `multizone` (14.5) |
| `ceus` loads | CEUS loadshape files and ZIP compositions, with sensitivities (14.6, 14.7) |
| `parking` loads | lighting from the `climate` insolation or the hour, ventilation, and chargers (14.8) |

The values are reproduced, not reconciled: the tests check gridlabd's
autotest assertions and outputs (14.10) and the validation reports the
differences from gridlabd's references (1.6).

## Files and formats

| format | read | write | reference |
|---|---|---|---|
| CEUS loadshape CSV (`FCZ01_*.csv`) | `commercial.ceus` (found with `arras.folders.findfile()`, once per model) | — | gridlabd `module/commercial/ceus.cpp`, `docs/Module/Commercial/CEUS.md` |

## Dependencies

| need | status |
|---|---|
| `arras` | ✔ `arras-energy/arras` `main` with arras-energy/arras#99 (no `commercial` package or entry point in `arras`): public modules, `arras._core`, `arras._values` (1.1), and `Model.module_installer` (`arras` decision 6.17) for the tests |
| `arras-climate` | ✔ dependency (`requirements.txt`, 1.2): imported for models with climate objects; the ported autotests load `module climate;` (1.3) |
| `arras-powerflow` | ✔ dependency (`requirements.txt`, 1.2): imported for objects of `powerflow` classes; brings `arras-pypower`, numpy, and scipy; the ported autotests load `module powerflow;` (1.3) |
| `arras-assert`, `arras-tape` | test only: the ported autotests load `module assert;` and `module tape;` (1.3) |
| third-party packages | none directly |
| `gridlabd` install | not needed; gridlabd's players, outputs, and CEUS files are committed (14.10) |

## Known issues to handle

- The package imports private `arras` modules (1.1) and
  `powerflow._common.isa()` (1.2); `arras` and `arras-powerflow` check a
  change to them against this repository's tests by hand before merging
  it, and this repository's CI tests `arras` `main` and `arras-powerflow`
  `main` weekly.
- The ported autotests are changed where `arras` needs it (IANA time
  zones, `starttime`, `#set stoptime` in the clock block, players for
  schedules, a swing parking meter, month-long CEUS runs; 14.10 and
  `src/commercial/_test/data/README.md`). `arras` reads a `#set stoptime`
  value in UTC (arras-energy/arras#73) and does not evaluate schedules
  (arras-energy/arras#29).
- A swing meter measures 0 for its own and its children's loads
  (arras-energy/arras-powerflow#3), so the parking meter's output
  (`test_parking_meter_reference.csv`) is not compared.
- The quirks kept from gridlabd (14.3, 14.5, 14.6, and the Caveats of
  each class) are each open for a decision: `Qi` in kW as Btu/h (#1),
  `hvac.energy` without a time factor (#2), the HVAC load divided by 1000
  (#3), `multizone` without effect (#4), the occupancy lag and unused
  holidays (#5), published values never computed (#6), the `e2solve()`
  convergence check (#7), `ceus` sensitivities (#8), and `parking` phases
  (#9).
- The Yakima TMY3 file is a copy of the one in `arras-climate`,
  `arras-residential`, and `arras-generators` (1.7); update the copies
  together.

## Open questions

14. (Numbered as in `arras`, where it was open question 14.) Should the
    `commercial` defects fixed in `arras` (14.3, 14.5 to 14.8) be filed
    and fixed in gridlabd? The `ceus` fixes (14.6, 14.7) change its loads
    by large factors, and the `office` schedule fix (14.3) changes the
    default schedule's hours (gridlabd's `1-5 8-17` occupies 8:00 to
    18:59).
