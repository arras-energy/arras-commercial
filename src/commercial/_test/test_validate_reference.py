"""The validation (`../_validate/validate_reference.py`, decision 1.6):
every case is within its tolerance, and the validation uses the same
references and threshold as the tests"""
# pylint: disable=missing-function-docstring

import importlib.util
import os

import pytest

PATH = os.path.join(os.path.dirname(__file__), "..", "_validate", "validate_reference.py")

def _validation():
    spec = importlib.util.spec_from_file_location("validate_reference", PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

validation = _validation()

def test_references():
    """Every autotest, player, and output the validation reads is in the
    test data folder, and the parking threshold is the one of
    `test_commercial_parking.py`"""
    for name in list(validation.PARKING.values()) + list(validation.OFFICE.values()):
        assert os.path.isfile(os.path.join(validation.DATA, name)), name
    for name in validation.cases():
        assert os.path.isfile(os.path.join(validation.DATA, f"{name}.glm")), name
    with open(os.path.join(os.path.dirname(__file__), "test_commercial_parking.py"), encoding="utf-8") as fh:
        assert f'"{validation.PARKING_THRESHOLD}"' in fh.read()

@pytest.mark.parametrize("case", validation.cases())
def test_validate(case):
    """Every value of the case is within its tolerance"""
    rows = validation.validate([case])
    assert rows and all(row["values"] > 0 for row in rows)
    assert [row for row in rows if row["outside"]] == []

def test_table():
    """The table has a row per case, and an unknown case is refused"""
    rows = [{"case": "x", "values": 1, "max_abs": 0.5, "at_abs": "row 2 a", "max_rel": 0.0,
        "at_rel": "", "rms_rel": 0.0, "outside": 1}]
    assert validation.table(rows).splitlines()[2] == "| x | 1 | 0.5 | row 2 a | 0 | - | 0 | 1 |"
    with pytest.raises(ValueError, match="unknown case"):
        validation.validate(["nonesuch"])

def test_metrics():
    """Errors, relative errors (not for a zero reference), and the count
    outside the tolerance"""
    row = validation.metrics("m", [("a", 1.1, 1.0), ("b", 0.0, 0.0), ("c", 0.5, 0.0)], lambda ref: 0.2)
    assert row["values"] == 3 and row["outside"] == 1
    assert row["max_abs"] == 0.5 and row["at_abs"] == "c"
    assert row["max_rel"] == pytest.approx(0.1) and row["at_rel"] == "a"
    inf, nan = float("inf"), float("nan")
    assert validation.metrics("m", [("a", inf, inf), ("b", nan, nan)], lambda ref: 0)["outside"] == 0
    assert validation.metrics("m", [("a", inf, 1.0), ("b", nan, 1.0)], lambda ref: 0)["outside"] == 2

def test_real():
    """Real parts of recorded values"""
    assert validation.real("10000+100j") == 10000
    assert validation.real("+59.0008") == 59.0008
    assert validation.real("-1.5e-3-2j") == -0.0015
    assert validation.real("7233") == 7233

def test_read_csv(tmp_path):
    """Headers in a first row or in the last `#` line before the data"""
    path = tmp_path / "a.csv"
    path.write_text("timestamp,x\n2020-01-01 00:00:00 PST,1\n", encoding="utf-8")
    assert validation._read_csv(str(path)) == (["timestamp", "x"], [["2020-01-01 00:00:00 PST", "1"]]) # pylint: disable=protected-access
    path.write_text("# file... a.csv\n# timestamp,x\n2020-01-01 00:00:00 PST,1\n# end of tape\n", encoding="utf-8")
    assert validation._read_csv(str(path)) == (["timestamp", "x"], [["2020-01-01 00:00:00 PST", "1"]]) # pylint: disable=protected-access

def test_failed_run(tmp_path):
    """A failed run raises, and so does text that is not in the autotest"""
    with pytest.raises(RuntimeError, match="is not found once"):
        validation.run(str(tmp_path), "test_parking.glm", replace={"nonesuch": ""})
    with pytest.raises(RuntimeError, match="failed with exit code"):
        validation._failed("x", type("R", (), {"returncode": 1, "stderr": ["e"]})()) # pylint: disable=protected-access
