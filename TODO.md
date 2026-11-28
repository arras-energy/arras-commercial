# Package

- [x] Move the `commercial` package from `arras` to its own distribution (see `DESIGN.md` group 1, arras-energy/arras#99)
- [x] Validation against gridlabd's parking output and office mass temperature (see `src/commercial/_validate/`)
- [x] Doctests of the README and the module docstrings
- [ ] Create the `approved` and `priority: *` labels
- [ ] Move the open `arras` issues specific to the package (arras-energy/arras#76 to #84, to become #1 to #9)
- [ ] GitHub Pages deploys from the Documentation workflow (https://arras-energy.github.io/arras-commercial; set Pages source to GitHub Actions)
- [ ] Re-run Validation after arras-energy/arras#99 is merged (until then `arras` `main` has its own `commercial` package)
- [ ] First release (`YEAR.MONTH.0`), after arras-energy/arras#99 is on `arras` `main`

# Module

- [x] The four classes of gridlabd's `module/commercial` and the `commercial::` globals (decision 14.1)
- [x] Every gridlabd autotest of `module/commercial/autotest/` ported (decision 14.10)
- [ ] Decide each kept gridlabd quirk (#1 to #9)
- [ ] Decide whether to file the fixed gridlabd defects upstream (`DESIGN.md` open question 14)
- [ ] Compare the parking meter with gridlabd's output once a swing meter measures its loads (arras-energy/arras#74)
- [ ] Raise test coverage of `office.py` (92%) and `_common.py` (89%)
