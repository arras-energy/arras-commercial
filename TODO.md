# Package

- [x] Move the `commercial` package from `arras` to its own distribution (see `DESIGN.md` group 1, arras-energy/arras#99)
- [x] Validation against gridlabd's parking output and office mass temperature (see `src/commercial/_validate/`)
- [x] Doctests of the README and the module docstrings
- [x] Create the `approved` and `priority: *` labels
- [x] Move the open `arras` issues specific to the package (arras-energy/arras#76 to #84, now #1 to #9)
- [ ] GitHub Pages deploys from the Documentation workflow (https://arras-energy.github.io/arras-commercial; set Pages source to GitHub Actions)
- [x] Re-run Validation after arras-energy/arras#99 is merged (arras-energy/arras#100, merged 2026-11-28; Validation passes on `main` since 2026-11-30, with `arras-powerflow` installed, #10)
- [x] Data dictionary `DATAMODEL.json` and its Mermaid diagrams `DATAMODEL.md`, maintained by `.github/datamodel.py` (decision 1.8, #12)
- [ ] First release (`YEAR.MONTH.0`), after arras-energy/arras#99 is on `arras` `main`

# Module

- [x] The four classes of gridlabd's `module/commercial` and the `commercial::` globals (decision 14.1)
- [x] Every gridlabd autotest of `module/commercial/autotest/` ported (decision 14.10)
- [ ] Decide each kept gridlabd quirk (#1 to #9)
- [ ] Decide whether to file the fixed gridlabd defects upstream (`DESIGN.md` open question 14)
- [ ] Compare the parking meter with gridlabd's output once a swing meter measures its loads (arras-energy/arras-powerflow#3)
- [ ] Raise test coverage of `office.py` (92%) and `_common.py` (89%)
