"""Values of the `commercial` module against independent reference values

Two references (decision 1.6), both from gridlabd (master 076e78a):

1. Parking powers: the lighting, ventilation, charger, and total power of
   the `parking` object of gridlabd's `test_parking` autotest for every
   hour of 2020 (`../_test/data/test_parking_reference.csv`), with the
   nightlight threshold set to the value gridlabd's comparison amounts to
   (5 W/sf, 53.8196 W/m^2; decision 14.8), within the 0.5 W of the
   recorder's `%.0lf` format.
2. Office mass temperature: the `mass_temperature` of the office of
   gridlabd's `test_commercial_mass_temperature_opt` autotest each second
   (`../_test/data/office_interior_temp.player`, which the autotest
   asserts against), within the autotest's `within .0001` (degF).

Run it from the repository root, with the package, `arras-assert`,
`arras-climate`, `arras-powerflow`, and `arras-tape` installed:

    python3 src/commercial/_validate/validate_reference.py [CASE ...]

It prints a markdown table of the metrics of each case and exits with the
number of cases that have values outside the tolerance.
`../_test/test_validate_reference.py` runs every case and checks that
none has.
"""

import os
import sys
import csv
import math
import shutil
import tempfile

from arras.oclass import Class
from arras.module import Module
from arras.model import Model
from arras.runner import Runner

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_test", "data")
"""The test data folder (ported autotests, gridlabd players and outputs)"""

PARKING = {"test_parking": "test_parking_reference.csv"}
"""The parking autotest and gridlabd's output of it for 2020, hourly"""

PARKING_THRESHOLD = "53.8196 W/m^2"
"""Nightlight threshold that gridlabd's comparison of `solar_global` (W/sf)
with the threshold's number (W/m^2) amounts to for the autotest's
`5 W/m^2` (decision 14.8)"""

PARKING_TOLERANCE = 0.5
"""Tolerance of a parking power (W): the recorders' `%.0lf` format"""

OFFICE = {"test_commercial_mass_temperature_opt": "office_interior_temp.player"}
"""The office autotest and the gridlabd player it asserts the mass
temperature against"""

OFFICE_TOLERANCE = 1e-4
"""Tolerance of the mass temperature (degF): the autotest's `within .0001`"""

def cases() -> list[str]:
    """The names of every case"""
    return list(PARKING) + list(OFFICE)

def run(folder:str, file:str, replace:dict[str,str]|None=None, recorders:list[dict]|None=None) -> Runner:
    """Run the autotest `file` in `folder`, with the test data copied there,
    after replacing text (`replace`, each text found once) and adding
    `recorders` (property values of recorder objects); module installs are
    turned off"""
    for name in os.listdir(DATA):
        if os.path.isfile(os.path.join(DATA, name)):
            shutil.copy(os.path.join(DATA, name), os.path.join(folder, name))
    with open(os.path.join(folder, file), encoding="utf-8") as fh:
        glm = fh.read()
    for old, new in (replace or {}).items():
        if glm.count(old) != 1:
            raise RuntimeError(f"{file}: '{old}' is not found once")
        glm = glm.replace(old, new)
    cwd = os.getcwd()
    os.chdir(folder)
    Class.reset()
    Module.reset()
    installer, Model.module_installer = Model.module_installer, None
    try:
        model = Model()
        model.read_glm(glm)
        for recorder in recorders or []:
            model.add_object("recorder", **recorder)
        return Runner(model=model)
    finally:
        Model.module_installer = installer
        Class.reset()
        Module.reset()
        os.chdir(cwd)

def metrics(case:str, pairs:list[tuple[str,float,float]], tolerance) -> dict:
    """Error metrics of `(where, value, reference)` pairs; `tolerance(ref)`
    is the largest error accepted"""
    row = {"case": case, "values": len(pairs), "max_abs": 0.0, "at_abs": "",
        "max_rel": 0.0, "at_rel": "", "rms_rel": 0.0, "outside": 0}
    squares = []
    for where, value, ref in pairs:
        same = value == ref or (math.isnan(value) and math.isnan(ref)) # equal infinities, nan for nan
        err = 0.0 if same else abs(value - ref)
        if err > row["max_abs"]:
            row["max_abs"], row["at_abs"] = err, where
        if ref != 0:
            rel = err / abs(ref)
            squares.append(rel*rel)
            if rel > row["max_rel"]:
                row["max_rel"], row["at_rel"] = rel, where
        if not err <= tolerance(ref):
            row["outside"] += 1
    row["rms_rel"] = math.sqrt(sum(squares)/len(squares)) if squares else 0.0
    return row

def _failed(case:str, runner:Runner) -> None:
    """Raise when a run did not succeed"""
    if runner.returncode != 0:
        raise RuntimeError(f"{case} failed with exit code {runner.returncode}: {runner.stderr[-3:]}")

def real(text:str) -> float:
    """Real part of a recorded complex value (`10000+100j`) or a number"""
    text = text.strip()
    for k in range(1, len(text)):
        if text[k] in "+-" and text[k-1] not in "eE":
            return float(text[:k])
    return float(text.rstrip("ijd"))

def _read_csv(path:str) -> tuple[list[str],list[list[str]]]:
    """The header and the data rows of a recorder or reference file: the
    header is the first row (`timestamp,...`, as `csv_header_type NAME`
    writes it), or the last `#` line before the data (`# timestamp,...`,
    as the default header writes it)"""
    header, rows = [], []
    with open(path, encoding="utf-8") as fh:
        for row in csv.reader(fh):
            if not row:
                continue
            if row[0].startswith("#"):
                if not rows and row[0].lstrip("# ") == "timestamp":
                    header = [row[0].lstrip("# ")] + row[1:]
            elif not header and not rows and row[0] == "timestamp":
                header = row
            else:
                rows.append(row)
    return header, rows

def parking(case:str, folder:str) -> list[dict]:
    """Row of the power errors of the parking autotest for every hour of
    2020 (the reference's rows; `arras` also records at the stop time,
    which is left out); missing rows count as values outside the
    tolerance"""
    runner = run(folder, f"{case}.glm", replace={'nightlight_threshold "5 W/m^2"': f'nightlight_threshold "{PARKING_THRESHOLD}"'})
    _failed(case, runner)
    header, expected = _read_csv(os.path.join(DATA, PARKING[case]))
    _, actual = _read_csv(os.path.join(folder, f"{case}.csv"))
    pairs = []
    for want, got in zip(expected, actual):
        for col in range(1, len(header)):
            pairs.append((f"{want[0]} {header[col]}", real(got[col]), float(want[col])))
    row = metrics(f"{case} parking power (W)", pairs, lambda ref: PARKING_TOLERANCE)
    row["outside"] += (len(header) - 1)*max(0, len(expected) - len(actual))
    return [row]

def office(case:str, folder:str) -> list[dict]:
    """Row of the mass temperature errors of the office autotest at each
    time of its gridlabd player (a value per second); the office's
    `mass_temperature` is recorded each second, at the autotest's own
    time steps, with 12 significant digits (the default `%+lg` writes 6,
    which is coarser than the tolerance), and a player time without a
    record counts as a value outside the tolerance"""
    with open(os.path.join(DATA, OFFICE[case]), encoding="utf-8") as fh:
        expected = [float(line.split(",", 1)[1]) for line in fh if "," in line]
    # stop at the player's last time, as ../_test/test_commercial_office.py does
    # (after it, the player keeps its last value while the office goes on)
    runner = run(folder, f"{case}.glm", replace={"module commercial;": "#set double_format=%+.12lg\nmodule commercial;",
            "object office {": "object office {\n\tname validated_office;",
            "stoptime '2000-01-01 0:00:16'": "stoptime '2000-01-01 0:00:15'"},
        recorders=[{"parent": "validated_office", "property": "mass_temperature", "file": "mass.csv",
            "interval": 1, "limit": len(expected)}])
    _failed(case, runner)
    _, actual = _read_csv(os.path.join(folder, "mass.csv"))
    pairs = [(f"+{k}s", real(got[1]), ref) for k, (ref, got) in enumerate(zip(expected, actual))]
    row = metrics(f"{case} mass_temperature (degF)", pairs, lambda ref: OFFICE_TOLERANCE)
    row["outside"] += max(0, len(expected) - len(actual))
    return [row]

def validate(names:list[str]|None=None) -> list[dict]:
    """Metrics of the cases (all of them by default), each run in a new
    temporary folder"""
    rows = []
    for name in names or cases():
        with tempfile.TemporaryDirectory() as folder:
            if name in PARKING:
                rows.extend(parking(name, folder))
            elif name in OFFICE:
                rows.extend(office(name, folder))
            else:
                raise ValueError(f"unknown case '{name}' (cases: {', '.join(cases())})")
    return rows

def table(rows:list[dict]) -> str:
    """Markdown table of the metrics"""
    lines = ["| Case | Values | Max abs error | at | Max rel error | at | RMS rel error | Outside tolerance |",
        "| ---- | -----: | ------------: | -- | ------------: | -- | ------------: | ----------------: |"]
    for row in rows:
        lines.append(f"| {row['case']} | {row['values']} | {row['max_abs']:.3g} | {row['at_abs'] or '-'} "
            f"| {row['max_rel']:.3g} | {row['at_rel'] or '-'} | {row['rms_rel']:.3g} | {row['outside']} |")
    return "\n".join(lines)

def main(args:list[str]) -> int:
    """Print the table of the cases named (all by default); returns the
    number of cases with values outside the tolerance"""
    rows = validate(args)
    print(table(rows))
    return sum(1 for row in rows if row["outside"])

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
