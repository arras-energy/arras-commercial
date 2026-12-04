[![Validation](https://github.com/arras-energy/arras-commercial/actions/workflows/validate.yaml/badge.svg)](https://github.com/arras-energy/arras-commercial/actions/workflows/validate.yaml)
[![Coverage](https://img.shields.io/endpoint?url=https%3A%2F%2Farras-energy.github.io%2Farras-commercial%2Fcoverage%2Fbadge.json)](https://arras-energy.github.io/arras-commercial/coverage/)
[![Documentation](https://github.com/arras-energy/arras-commercial/actions/workflows/deploy-pages.yml/badge.svg)](https://github.com/arras-energy/arras-commercial/actions/workflows/deploy-pages.yml)

# arras-commercial

The gridlabd `commercial` module for [Arras Energy](https://www.arras.energy/), implemented in Python for the [`arras`](https://github.com/arras-energy/arras) engine. Its objects model commercial buildings and their loads during an `arras` simulation: an `office` is a single-zone office with an equivalent thermal parameter (ETP) model of its air and mass, an HVAC thermostat with economizer and auxiliary heat, lights, plugs, an occupancy schedule, and autosized equipment, taking its weather from a `climate` object; a `multizone` transfers heat between two offices; a `ceus` object is a building load built from California Commercial End-Use Survey (CEUS) loadshapes with a ZIP composition per end use, posted to its parent `powerflow` meter; and a `parking` object is a parking structure's lighting, ventilation, and EV chargers, posted to its parent `powerflow` load. The package provides every class gridlabd's `module/commercial` registers, and the `commercial::` globals. gridlabd's quirks are kept or fixed as each class's documentation lists. The package reproduces gridlabd's parking output for every hour of a year and its office mass temperature trace (see `src/commercial/_validate/README.md`).

## Documentation

See https://arras-energy.github.io/arras-commercial for the classes, their properties and behavior, and the differences from gridlabd.

See https://arras-energy.github.io/arras for the `arras` engine, and https://docs.gridlabd.us/ for HiPAS GridLAB-D.

## Installation

`arras` installs this package itself the first time a model loads the module (`module commercial;`) and no installed package provides it: it finds this repository, `arras-energy/arras-commercial`, and installs it with `pip` into the running Python (see `arras.model.install_module()`). To install it ahead of time, for example on a computer without network access at run time:

```bash
pip install "arras-commercial @ git+https://github.com/arras-energy/arras-commercial"
```

The package needs Python 3.12 and `arras`, which `pip` installs from `arras-energy/arras` when it is not installed already; an installed `arras` is kept. Offices get their weather from the `climate` module (distribution `arras-climate`), which `arras` installs in the same way when a model loads it; without a `climate` object an office uses a constant outdoor temperature (59 degF) and no solar gains.

## Example

A model loads the module as gridlabd does, with `module commercial;`. An office occupied at all hours, starting cold, heats until its air is at the heating setpoint less half the deadband:

```python
>>> from arras import Model, Runner
>>> import commercial
>>> m = Model()
>>> m.read_glm("""
... clock { timezone "UTC"; starttime "2020-01-01 00:00:00"; stoptime "2020-01-01 06:00:00"; }
... module commercial { warn_control FALSE; }
... object office { name hq; floor_area 4000 sf; air_temperature 60; schedule "0-6 0-23"; lights.capacity 10; lights.fraction 1; }
... """)
>>> Runner(model=m).returncode
0
>>> round(float(m.get_property("hq", "air_temperature")))     # heats on at 69 degF (setpoint 70, deadband 1)
69
```

A parking structure on a `powerflow` load gives the load a third of its total power on each phase:

```python
>>> m = Model()
>>> m.read_glm("""
... clock { timezone "UTC"; starttime "2020-01-01 00:00:00"; stoptime "2020-01-01 01:00:00"; }
... module powerflow;
... module commercial;
... object meter { name m; bustype SWING; phases ABC; nominal_voltage 480;
...     object load { name ld; phases ABC; nominal_voltage 480;
...         object parking { name garage; lighting_nightonly FALSE; lighting_capacity 10+1j kVA;
...             ventilation_power 5 kVA; charger_unit_power 6+0.6j kVA; charger_active 2; };
...     };
... }
... """)
>>> Runner(model=m).returncode
0
>>> m.get_property("garage", "total_power")     # VA: lighting, ventilation, and two chargers
'27000.0+2200.0j'
>>> m.get_property("ld", "base_power_A")       # VA: a third of the real part
'9000.0'
```

The classes are registered in gridlabd's order:

```python
>>> [oclass.name for oclass in commercial.classes()]
['office', 'multizone', 'ceus', 'parking']
```

## Maintenance

```bash
python3.12 -m venv .venv && . .venv/bin/activate
pip install -e . pytest pytest-cov
pip install --no-deps "arras-assert @ git+https://github.com/arras-energy/arras-assert" \
    "arras-climate @ git+https://github.com/arras-energy/arras-climate" \
    "arras-tape @ git+https://github.com/arras-energy/arras-tape"
pip install "arras-powerflow @ git+https://github.com/arras-energy/arras-powerflow"
pytest --cov                                               # tests, with coverage
python3 src/commercial/_validate/validate_reference.py    # values against gridlabd's references
python3 .github/check_manifest.py                          # MANIFEST.md covers every file
python3 .github/datamodel.py                               # DATAMODEL.json and DATAMODEL.md from the classes
make docs                                                  # documentation in docs/
```

The ported gridlabd autotests load the `assert`, `climate`, `powerflow`, and `tape` modules, so the tests need `arras-assert`, `arras-climate`, `arras-powerflow`, and `arras-tape`; `--no-deps` keeps the installed `arras`, and `arras-powerflow` is installed with its dependencies (`numpy`, `scipy`, `arras-pypower`), which `arras` no longer provides (arras-energy/arras#131). To test with an `arras` working copy rather than its `main`, install it first (`pip install -e ../arras`), then this package with `pip install --no-deps -e .`, so that `pip` keeps it. See `src/commercial/_test/README.md` for what the tests check and `src/commercial/_validate/README.md` for the validation. The coverage report for `main` is published at https://arras-energy.github.io/arras-commercial/coverage/.

Contributors: see [CONTRIBUTING.md](CONTRIBUTING.md). The design and its decisions are in [DESIGN.md](DESIGN.md), a map of the files in [MANIFEST.md](MANIFEST.md), and the data dictionary of the classes in [DATAMODEL.json](DATAMODEL.json), with its Mermaid diagrams in [DATAMODEL.md](DATAMODEL.md).

## Source Code Repositories

See https://github.com/arras-energy for the project's repositories.
