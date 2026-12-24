# Design

## Requirements

| # | Requirement | How it is met |
|---|---|---|
| R1 | Report battery level | Fuel gauge in the wall box: percentage, voltage, charging state |
| R2 | Report valve position, 0-100% | Motor shaft encoder, scaled between the calibrated ends |
| R3 | Set valve position, 0-100% | Home Assistant `valve` entity with position, plus a `number` |
| R4 | Calibrate both ends | Automatic, from motor current; manual override available |
| R5 | Connect to Home Assistant | ESPHome |
| R6 | Stop batteries being a chore | USB-C power where possible; otherwise one 18650, recharged in place |
| R7 | Hand-solderable or made by JLCPCB | Modules for the prototype, assembled PCB for the rollout |

Position is defined as **0% = valve shut, 100% = fully open**.

## Architecture

```
 radiator valve                                wall box, away from the heat
+------------------+   flat white Cat6 lead   +--------------------------------+
| motor + encoder  |==========================| ESP32-C6     motor driver      |
| lead screw       |   (8 wires, RJ45)        | 18650 cell   USB-C charging    |
| pipe temp sensor |                          | temp/humidity  button + LED    |
+------------------+                          +--------------------------------+
                                                   | Wi-Fi first, Thread later
                                              Home Assistant (ESPHome)
```

Splitting the unit in two has these advantages over a one-piece TRV:

- The lithium cell stays away from the radiator.
- Room temperature is measured in the room instead of next to hot metal.
- The radio is clear of the radiator and pipework.
- The head has no battery or circuit board to house, so it can be small.
- One box can drive two heads, for rooms with two radiators.

### The cable

A flat Cat6 patch lead is thin, white, cheap and sold in every length. This is
**not Ethernet**. The box socket must be labelled, because a passive PoE
injector could damage the electronics.

| Pin | Use | Pin | Use |
|---|---|---|---|
| 1 | Motor + | 5 | 3.3 V |
| 2 | Motor - | 6 | Ground |
| 3 | Encoder A | 7 | 1-Wire (pipe temperature) |
| 4 | Encoder B | 8 | Ground |

## Valve head

Commercial actuators give useful targets:

- [Siemens SSA911](https://sid.siemens.com/r/A6V14128236/27143496459___en-US_30568181515)
  fits M30x1.5 valves needing 90 N, shut at 9.0 mm or more and fully open at
  14.5 mm or less.
- [Resideo Thera-6](https://homecomfort.resideo.com/sites/Europe/en-GB/Solutions/energy_saving_solutions/Pages/thera-6.aspx)
  lists a 90 N closing force and an 11.5 mm closing dimension.

Those figures came from search excerpts, so check them against the datasheets.
Design targets: **120 N** of push and **at least 7 mm** of travel, enough to
cover the 9.0-14.5 mm range with room to fit the head unloaded.

- **Motor:** N20 geared DC motor with a magnetic encoder. It needs about
  160 mN.m for a 2x margin on an M5 screw.
- **Screw:** M5x0.8 or finer. It self-locks, so the valve holds position with
  the motor off. A Tr8x8 printer lead screw would be pushed back by the pin.
- **Load path:** metal wherever possible (bought M30x1.5 nut, brass screw nut,
  small thrust bearing). Plastic under constant load near a hot pipe creeps,
  which would show up as calibration drift.
- **Printed parts:** ASA for the head. PLA is unsuitable because it softens at
  about 60 C. PETG is fine for the wall box.

## Calibration

The motor drives the pin in slowly while logging current against position:

1. **Free travel:** low, flat current.
2. **Contact with the pin:** current steps up. This is 100% open.
3. **Spring compression:** current climbs steadily.
4. **Seat:** current climbs sharply. This is 0%.

Both ends are stored in flash. The head then backs off so that it never rests
against a hard stop. Comparing each new trace with the stored one also reveals
a sticking pin, a worn seat or a head that has worked loose.

Most radiator valves deliver most of their flow in the first part of the
stroke, so 50% travel is not 50% heat. The mechanical position is always
reported. A corrected scale can be added once pipe temperatures are logged.

## Control and Home Assistant

- The control loop runs **in the wall box**, using its own temperature sensor.
  Home Assistant supplies the setpoint, so rooms still heat if it is down.
- **Modes:** automatic (hold a temperature) and manual (hold a position).
- **Entities:** climate, valve position, battery, room temperature and
  humidity, pipe temperature, last calibration, fault text, calibrate button.
- **Existing demand logic:** the position sensor can take the `trv_position`
  label, so the current boiler automation should work without changes.
- **Failsafe:** on a nearly flat battery, the valve moves to a frost-safe
  opening while it still has the energy. That opening must not count as heat
  demand. At or above the 15% demand threshold it would run the boiler
  indefinitely, so demand needs its own signal or the opening must be lower.

## Power

Estimates from `tools/sizing.py` for one 3000 mAh 18650. They rest on assumed
currents, so treat them as rough until measured.

| Mode | Estimated life | Trade-off |
|---|---|---|
| USB-C connected | Unlimited; about 3 days if power fails | Needs a socket nearby |
| Wi-Fi, waking every 15 min | 5-6 months | Commands wait for the next wake |
| Wi-Fi, waking every 5 min | 2-3 months | Same, with a shorter wait |
| Thread, sleepy device | 8-15 months | Needs a Thread border router |

The motor uses only about 2 mAh a day. The radio decides battery life.

Thread in ESPHome is a later step. According to search excerpts of its
[documentation](https://esphome.io/components/openthread/), over-the-air
updates do not work while a poll period is set. A
[forum report](https://community.home-assistant.io/t/esphome-thread-deep-sleep-unavailable-entities-weird-behavior/960959)
describes entities going unavailable after deep sleep. The ESP32-C6 supports
Wi-Fi and Thread, so switching later is a firmware change.

## Extra features

In order of value for effort:

1. **Proof of heat.** The pipe sensor shows whether hot water arrived after the
   valve opened. That separates "valve open" from "radiator heating" and
   catches stuck pins, airlocks and a boiler that did not fire.
2. **Seized-pin prevention.** A full stroke every week or two through summer.
3. **Quiet hours.** Fewer, slower movements at night in bedrooms.
4. **Open-window detection** from a rapid fall in room temperature.
5. **Proportional demand.** Report how much heat each room wants, so the boiler
   logic can ignore one valve that is barely open.
6. **Balancing assistant.** Compare warm-up times across radiators and suggest
   lockshield adjustments.
7. **Self-charging from the radiator.** A thermoelectric generator on the pipe
   tops up the cell. [ZHAW](https://www.zhaw.ch/en/engineering/institutes-centres/ines/energy-self-sufficient-systems/smart-radiator)
   has demonstrated a self-powered valve, and Micropelt sold one. This is an
   experiment for after the basic version works; the board should have a spare
   charging input for it.

## Prior art

- [floor-heating-proportional-valve](https://www.github.com/nliaudat/floor-heating-proportional-valve):
  printed actuator with an N20 motor, ESP32-C3 and ESPHome. The closest match.
  Its licence is CC BY-NC-SA, so do not copy parts of it in without deciding
  whether that licence suits this repository.
- [VdMot_Controller](https://github.com/Lenti84/VdMot_Controller): drives
  HmIP-VDMOT heads, counting motor turns from back-EMF. Those heads are a
  ready-made fallback if the printed one disappoints.
