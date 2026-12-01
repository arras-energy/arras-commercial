# `commercial` data model

Classes of the `commercial` module and their published properties, generated from `DATAMODEL.json` by `.github/datamodel.py`; don't edit this file, run `python3 .github/datamodel.py` instead.

Members are `type name [unit]`; an `object` property shows the class it refers to as `object~class~` when it refers to one class. Solid arrows are published inheritance (gridlabd `PT_INHERIT`): the class has its parent's properties. Dotted arrows are `object` properties that refer to another class of the module shown in the same diagram, labeled with the names of those properties. A parent class shown without members is drawn in full in another diagram. `DATAMODEL.json` has the keywords, flags, defaults, and descriptions.

## Overview

All the classes, with inheritance and references, without their members.

```mermaid
classDiagram
    direction LR
    class office
    class multizone
    class ceus
    class parking
    multizone ..> office : from to
```

## Classes

The classes with their published properties.

```mermaid
classDiagram
    direction LR
    class office {
        double floor_area [sf]
        double floor_height [ft]
        double exterior_ua [Btu/degF/h]
        double interior_ua [Btu/degF/h]
        double interior_mass [Btu/degF]
        double glazing [sf]
        double glazing.north [sf]
        double glazing.northeast [sf]
        double glazing.east [sf]
        double glazing.southeast [sf]
        double glazing.south [sf]
        double glazing.southwest [sf]
        double glazing.west [sf]
        double glazing.northwest [sf]
        double glazing.horizontal [sf]
        double glazing.coefficient [pu]
        double occupancy
        double occupants
        char256 schedule
        double air_temperature [degF]
        double mass_temperature [degF]
        double temperature_change [degF/h]
        double outdoor_temperature [degF]
        double Qh [Btu/h]
        double Qs [Btu/h]
        double Qi [Btu/h]
        double Qz [Btu/h]
        enumeration hvac_mode
        double hvac.cooling.balance_temperature [degF]
        double hvac.cooling.capacity [Btu/h]
        double hvac.cooling.capacity_perF [Btu/degF/h]
        double hvac.cooling.design_temperature [degF]
        double hvac.cooling.efficiency [pu]
        double hvac.cooling.cop [pu]
        double hvac.heating.balance_temperature [degF]
        double hvac.heating.capacity [Btu/h]
        double hvac.heating.capacity_perF [Btu/degF/h]
        double hvac.heating.design_temperature [degF]
        double hvac.heating.efficiency [pu]
        double hvac.heating.cop [pu]
        double lights.capacity [kW]
        double lights.fraction [pu]
        double plugs.capacity [kW]
        double plugs.fraction [pu]
        complex demand [kW]
        complex total_load [kW]
        complex energy [kWh]
        double power_factor
        complex power [kW]
        complex current [A]
        complex admittance [1/Ohm]
        complex hvac.demand [kW]
        complex hvac.load [kW]
        complex hvac.energy [kWh]
        double hvac.power_factor
        complex lights.demand [kW]
        complex lights.load [kW]
        complex lights.energy [kWh]
        double lights.power_factor
        double lights.heatgain_fraction
        double lights.heatgain [kW]
        complex plugs.demand [kW]
        complex plugs.load [kW]
        complex plugs.energy [kWh]
        double plugs.power_factor
        double plugs.heatgain_fraction
        double plugs.heatgain [kW]
        double cooling_setpoint [degF]
        double heating_setpoint [degF]
        double thermostat_deadband [degF]
        double control.ventilation_fraction
        double control.lighting_fraction
        double ACH
    }
    class multizone {
        object~office~ from
        object~office~ to
        double ua
    }
    class ceus {
        double floor_area [sf]
        method filename
        method composition
        double total_real_power [W]
        double total_reactive_power [W]
        complex total_power_A [W]
        complex total_power_B [W]
        complex total_power_C [W]
        object weather
        object tariff
    }
    class parking {
        object~climate.climate~ weather
        bool lighting_nightonly
        complex lighting_capacity [VA]
        int16 charger_installed
        double charger_active
        complex charger_unit_power [VA]
        complex lighting_power [VA]
        complex ventilation_power [VA]
        complex charger_power [VA]
        complex total_power [VA]
    }
    multizone ..> office : from to
```
