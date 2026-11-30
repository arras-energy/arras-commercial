Validation
----------

## Values against gridlabd's references

Does the package give the values that gridlabd gives for the same models?
The tests check that the ported gridlabd autotests pass their assertions
and match gridlabd's outputs (decision 14.10); this measures how close the
values are and records the figures (decision 1.6). The class definitions
are checked against gridlabd's published properties by
`../_test/test_commercial_module.py`.

Run it from the repository root, with the package, `arras-assert`,
`arras-climate`, `arras-powerflow`, and `arras-tape` installed:

	python3 src/commercial/_validate/validate_reference.py [CASE ...]

`CASE` is the name of an autotest (`test_parking`,
`test_commercial_mass_temperature_opt`). It prints a markdown table of the
metrics of each case and exits with the number of cases that have values
outside the tolerance. `../_test/test_validate_reference.py` runs every
case and checks that none has, so a change that moves a value outside its
tolerance shows up as a test failure. The whole validation takes about 25
seconds (most of it the year of the parking autotest).

### Inputs

| Input | File | Basis |
| ----- | ---- | ----- |
| parking powers | `../_test/data/test_parking_reference.csv` | written by gridlabd (master 076e78a) for its `test_parking` autotest: `lighting_power`, `ventilation_power`, `charger_power`, and `total_power` (W, real parts, `%.0lf`) every hour of 2020 (8784 rows) |
| office mass temperature | `../_test/data/office_interior_temp.player` | the gridlabd values that the `test_commercial_mass_temperature_opt` autotest asserts the office's `mass_temperature` against, `within .0001` (degF), each second for 15 seconds (16 values, 6 significant digits) |
| models | `../_test/data/test_parking.glm`, `test_commercial_mass_temperature_opt.glm` | the ported gridlabd autotests (changes in `../_test/data/README.md`) |
| weather | `../_test/data/WA-Yakima_Air_Terminal.tmy3` | the TMY3 file the parking autotest reads |

### Procedure

1. For each case, copy the test data to a new temporary folder and run the
   autotest there with `arras.runner.Runner`, with module installs turned
   off (`run()`).
2. Parking (`parking()`): set the nightlight threshold to 53.8196 W/m^2,
   the value that gridlabd's comparison of `solar_global` in W/sf with the
   number of the autotest's `5 W/m^2` amounts to (decision 14.8), run the
   year, and compare each power of each hour with gridlabd's; a value is
   outside the tolerance when its error is larger than 0.5 W (the
   recorders' `%.0lf` format). Missing rows count as outside; `arras`
   also records at the stop time, which has no reference row.
3. Office mass temperature (`office()`): name the office, stop at the
   player's last time (0:00:15, as `../_test/test_commercial_office.py`
   does), record its `mass_temperature` each second with 12 significant
   digits (`double_format`), and compare each value with the player's; a
   value is outside the tolerance when its error is larger than 1e-4 degF.
   A player time without a record counts as outside.
4. Metrics (`metrics()`): the number of values, the largest absolute and
   relative errors and where they occur, the root mean square relative
   error (over the nonzero references), and the number of values outside
   the tolerance.

### Results

2026-11-28, `arras-commercial` 0.0.0 (the code moved from `arras`
dd59d54), `arras` with arras-energy/arras#99, Python 3.12.3:

| Case | Values | Max abs error | at | Max rel error | at | RMS rel error | Outside tolerance |
| ---- | -----: | ------------: | -- | ------------: | -- | ------------: | ----------------: |
| test_parking parking power (W) | 35136 | 0 | - | 0 | - | 0 | 0 |
| test_commercial_mass_temperature_opt mass_temperature (degF) | 16 | 7.65e-05 | +14s | 1.3e-06 | +14s | 5.58e-07 | 0 |

Every value is within its tolerance. The parking powers equal gridlabd's
in every hour of 2020; the office mass temperatures are within 7.7e-5
degF of gridlabd's 6-digit values (tolerance 1e-4), an error that the
rounding of the player's values (up to 5e-5) accounts for in part.

### Known gaps

- With the documented threshold (`5 W/m^2` compared in W/m^2, 14.8), the
  lighting of the hours that gridlabd lit while there was some sun
  differs from gridlabd's (10000 W in gridlabd, 0 here), by design;
  `../_test/test_commercial_parking.py` checks that only those hours
  differ.
- The parking meter's gridlabd output
  (`../_test/data/test_parking_meter_reference.csv`) is not compared: the
  meter is the swing bus, and a swing meter measures 0 for its children's
  loads in `powerflow` (arras-energy/arras-powerflow#3).
- The office reference is 16 values over 15 seconds of one heating
  autotest; the other office autotests are `_opt` tests whose asserted
  values gridlabd's own code does not give (14.10), so they are not used
  as references.
- `multizone` and `ceus` have no gridlabd reference outputs: `multizone`
  has no autotest output, and the `ceus` autotests plot rather than check
  their results (the tests check their loads against values computed in
  the tests).
- No threshold beyond the autotests' tolerances is set (eudoxys-package
  guidelines: no thresholds before results are reviewed).

### Comparison with published methods

The office ETP model is gridlabd's (`module/commercial/office.cpp`), and
the parking model follows `docs/Module/Commercial/Parking.md`; this
validation compares against gridlabd's implementation, not against
measured buildings.
