# Decisions

**Proposed** means recommended but not yet agreed or tested.

| # | Decision | Status | Reason |
|---|---|---|---|
| D1 | Separate valve head and wall box | Agreed | Original idea; keeps battery, radio and sensor away from heat |
| D2 | ESPHome firmware | Agreed | Already used for the motorised blinds |
| D3 | One board that runs from USB-C or an 18650 | Proposed | The same design suits radiators with and without a nearby socket |
| D4 | N20 geared DC motor with encoder | Proposed | Compact, enough torque, real position feedback, usable current signal |
| D5 | M5x0.8 self-locking screw | Proposed | Holds position unpowered |
| D6 | ESP32-C6 | Proposed | Wi-Fi now, Thread later, same board |
| D7 | Flat Cat6 lead between head and box | Proposed | Eight wires, unobtrusive, any length off the shelf |
| D8 | Control loop runs in the wall box | Proposed | Heating survives a Home Assistant or network failure |
| D9 | DRV8214 motor driver on the PCB | Proposed | Senses current and stall, and counts motor turns. If that proves accurate, the encoder can go |

## Rejected

| Option | Why |
|---|---|
| 28BYJ-48 stepper, direct drive | About 0.4x the torque needed. A 5:1 gear gives 1.5x, but adds bulk, and lost steps go unnoticed |
| NEMA 17 + TMC2209, as in the blinds | Too large and heavy to hang on a valve |
| Tr8x8 lead screw | Back-drives, so the motor would need constant holding current |
| Battery in the head | Heat, bulk, and the same awkward recharging as today |

## Open questions

| # | Question | Affects |
|---|---|---|
| Q1 | Which radiators can have a USB supply nearby? | D3, wake interval, whether Thread matters |
| Q2 | What make and thread are the valve bodies? | Head design, adapters |
| Q3 | Which parts are already in stock? | Prototype parts list |
| Q4 | Is there a Thread border router Home Assistant can use? | Thread option |
| Q5 | Should the wall box have a display or dial, or just a button? | Enclosure, battery life |
