# Bench tests

Tests 1 to 3 need no new parts. Do them before any CAD.

**Take off only the TRV head. Never unscrew the valve body or the pin's gland
nut: the system is under pressure and the water may be hot.** Without a head,
the valve springs fully open.

## 1. Survey the radiators

| Radiator | Valve make/model | Thread | Socket within 2 m? | Wi-Fi at box position (dBm) |
|---|---|---|---|---|
| | | | | |

## 2. Measure the valve pin

Use calipers, and measure at least two valves (all of them if makes differ).

| Valve | Pin height, released (mm) | Pin height, shut (mm) | Travel (mm) | Force to shut (N) |
|---|---|---|---|---|
| | | | | |

Measure from the face that the head seats against. For force, press the pin
with a flat rod through a luggage or kitchen scale: 1 kg is 9.8 N, so expect
roughly 5-10 kg. Pass: 90 N or less, and 5.5 mm of travel or less.

## 3. Open up a spare or failed TRV

Photograph the gear train, motor, screw and M30 nut. Note the motor voltage. It
is a working example of this mechanism, and may supply parts for the first rig.

## 4. First powered rig

Parts: ESP32 board, N20 motor with encoder, DRV8833 module, INA219 module,
M5 screw and nut, printed frame.

| Check | Pass |
|---|---|
| Push against a scale | 120 N without stalling |
| Current trace against position | Pin contact and seat both visible |
| Repeatability over 20 calibrations | Seat position within 0.1 mm |
| Holding when unpowered | No movement overnight against the pin |
| Noise at 1 m | Acceptable in a bedroom at night |
| Energy per full stroke | Compare with the 4.9 J estimate |

## 5. On a hot radiator

Fit the rig to one radiator for a week. Log head temperature, seat drift and
missed moves. This decides the filament and whether the load path is stiff
enough. PCB work starts after it passes.
