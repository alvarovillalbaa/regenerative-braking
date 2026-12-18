# ME-06 · Regeneration under abrupt acceptance loss

**How much recovery survives battery acceptance loss on an equal-speed braking event?**

On the 48 held-out challenges per arm, friction alone met the requested force in **30**, full blending in **20**, and reserve-limited blending in **20**. In the 20 cases passed by all arms, mean battery recovery was **57.23 kJ** with full blending and **35.61 kJ** with reserve limiting. Neither blending rule maintained full service in any of the 16 held-out dropout challenges.

## What was measured

The [ME-02 load fixture](ME-02.json) supplies a time-varying longitudinal force ceiling at a fixed slip proxy. A single corner follows a prescribed 24 to 0 m/s ramp over 6 s. At each 1/480 s interval the regenerative fraction is capped by grip and battery acceptance. The friction actuator can decrease instantly and increase only at its imposed slew rate. Preloading the first sample isolates later transients.

The 1.6 Hz records serve as reference cases. The held-out 5 and 11.4 Hz inputs cross two friction rise rates with three acceptance histories including loss at 2 s. Service requires peak force deficit below 10⁻⁶ N. Unmet work tracks the part of the prescribed energy change that would need an outside force. Failed cases cannot establish stopping distance, realized heat at an actual stop or braking safety. A lumped 3600 J/K rotor proxy exchanges heat at 40 W/K to a 25 °C environment.

Midpoint mechanical work balances initial kinetic energy against storage, conversion, friction and missed work within 10⁻⁵ J. A trapezoidal cooling integral checks the exponential thermal update. The disturbance is periodic even as speed falls. A successor should evolve wheel slip, speed and thermal capacity jointly and compare only completed trajectories.

## Scope and reproducibility

The [FASTSim overview](https://www.nlr.gov/transportation/fastsim) provides context for powertrain accounting. This single-corner exercise is an independent prescribed-demand model.
All values are explicit study assumptions or synthetic outputs. Held-out conditions were excluded from selection. They were visible to the author.

[Study protocol](protocol.json) · [Calculation](run.py) · [First result and case records](result.json)

Run `python3.12 -B run.py --verify` in this directory. The standard-library runner recomputes the cases and checks exact JSON bytes, including source, protocol and input hashes. The original runtime was CPython 3.12.14. A different math library can change the last digits. Preserve any discrepancy for investigation. The capture option uses exclusive creation to protect the initial record.
