Testing
-------

From the repository root:

	python3 -m venv .venv
	. .venv/bin/activate
	pip install -e . pytest pytest-cov
	pip install --no-deps "arras-assert @ git+https://github.com/arras-energy/arras-assert" \
	    "arras-climate @ git+https://github.com/arras-energy/arras-climate" \
	    "arras-tape @ git+https://github.com/arras-energy/arras-tape"
	pip install "arras-powerflow @ git+https://github.com/arras-energy/arras-powerflow"
	pytest --cov

The package must be installed (editable or not), because `Model` finds the
module through the `arras.modules` entry point in `pyproject.toml`. The
ported autotests load `module assert;`, `module climate;`, `module
powerflow;`, and `module tape;`, so `arras-assert`, `arras-climate`,
`arras-powerflow`, and `arras-tape` are test dependencies (decision 1.3);
`--no-deps` keeps the installed `arras`, and `arras-powerflow` is installed
with its dependencies (`numpy`, `scipy`, `arras-pypower`), which `arras` no
longer provides (arras-energy/arras#131). The tests use no network and no
credentials (the repository `conftest.py` turns `arras` module installs
off), and finish in about two minutes (most of it the year-long parking
autotest, which the validation runs again).

`conftest.py` runs each test in an empty temporary folder with empty
`arras.oclass.Class.registry` and `arras.module.Module.registry`, and
ignores the `data` folder when collecting tests. `commercial_helpers.py`
provides `model()` and `run()` (GLM text after a clock and `module
commercial`), `copy_data()` (the data folder, with the Yakima TMY3 file),
`errors()`, `warnings()`, and `player_values()`; it is a module of its
own so that the tests import helpers by a name no other package's tests
use (`arras` decision 1.11). `commercial_msgs.py` is an event handler module for the message
tests.

test_commercial_module.py
-------------------------

The entry point registers the four classes in gridlabd's order, with
gridlabd's pass configurations, readiness levels, properties (in order),
units, keywords, and create() defaults; the globals are created in
gridlabd's order with its defaults; handlers need a running simulation;
messages follow the object and module flags.
The module docstring examples and the README examples run as doctests
(decision 1.3).

test_commercial_solvers.py
--------------------------

`e2solve()` in each branch (dominant terms, signs, extremum and inflexion
before and after 0, Newton's method) gives a time that satisfies the
equation or `nan`; gridlabd's convergence counter is reproduced; C
arithmetic.

test_commercial_office.py
-------------------------

The schedule (the documented example, `*`, out of range, syntax errors),
`SetPowerFactor()`, defaults and autosizing (with the formulas), every
initialization check with gridlabd's message, `glazing` order, climate
linkage and the static climate, the mass temperature against the
gridlabd values of the autotest each second, end uses and `Qi`, each
thermostat mode, the economizer and cooling loads and COP, heating
cycles and energies, iterations at the same time, warnings, the
occupancy lag, and a sync error.

test_commercial_multizone.py
----------------------------

Ranks, the heat transfer amounts of one synchronization, and gridlabd's
errors for missing or wrong zones and UA.

test_commercial_ceus.py
-----------------------

CEUS files (a real file, sharing, every error), compositions (terms,
`Oh`, every error), sensitivities and domains, the row of a local time,
the loads given to the parent meter and the totals (computed in the
test), compositions on their own end use, a temperature sensitivity,
the parent warnings, floor area, hourly events, presync clearing, and
`filename`.

test_commercial_parking.py
--------------------------

A month of the parking autotest against gridlabd's reference output:
every value equal with the threshold that gridlabd's comparison amounts
to, and with the documented threshold only lighting hours that have some
sun differ; the parent load's base powers; the night hours without
weather; initialization errors.

test_commercial_autotest.py
---------------------------

Each ported gridlabd autotest (`data/`, see `data/README.md`): `_err`
tests fail with gridlabd's message, the others succeed without errors
(`_opt` tests are not checked, except the economizer test). The parking
autotest's ventilation and charger powers equal gridlabd's for every hour
of 2020; the CEUS autotest writes a month of positive, balanced loads.

test_validate_reference.py
--------------------------

The validation (`../_validate/validate_reference.py`, decision 1.6): each
case (the parking year with gridlabd's threshold, the office mass
temperature) is within its tolerance; the references it reads are in
`data/` and its parking threshold is the one of
`test_commercial_parking.py`; its metrics, table, file reading, and
errors.
