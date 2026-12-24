# Decisions

**Proposed** means recommended but not yet agreed or tested.

| # | Decision | Status | Reason |
|---|---|---|---|
| D1 | Separate valve head and wall box | Agreed | Original idea; keeps battery, radio and sensor away from heat |
| D2 | ESPHome firmware | Agreed | Already used for the motorised blinds |
| D3 | Battery first: one 2000 mAh LiPo pouch, charged over USB-C | Agreed | No radiator has a convenient socket. It plugs in, with no contacts to wire. Estimated 180-340 days per charge |
| D4 | N20 geared DC motor with encoder | Agreed | Small, light, real position feedback, usable current signal. Torque from one lithium battery still to be tested |
| D5 | M5x0.8 self-locking screw | Proposed | Holds position unpowered |
| D6 | ESP32-C6 with Thread | Agreed in principle | Responsive on battery. Depends on bench test 1 |
| D7 | Flat Cat6 lead between head and box | Proposed | Eight wires, unobtrusive, any length off the shelf |
| D8 | Control loop runs in the wall box | Proposed | Heating survives a Home Assistant or network failure |
| D9 | DRV8833 motor driver module, with its current read through the limit resistor | Proposed | Hardware current limit, starting at 0.2 A. The module's own resistor must come off |
| D10 | M30x1.5 collar, screwed onto the existing adapters | Agreed | Every radiator has the same clamp-on adapter, with an M30-size thread on its outer end. It stays in place. Thread still to be measured |
| D11 | No screen: + and − buttons and two lights | Agreed | Cost. Home Assistant shows the rest |
| D12 | ZBT-2 as the Thread border router | Proposed | Separate from the working Zigbee network |
| D13 | Printed parts with off-the-shelf metal hardware | Agreed | Must be makeable at home at a reasonable cost |
| D14 | PETG for the printed parts | Agreed for the prototype | Easier to print than ASA. Switch the nose and collar to ASA if the adapter runs above about 60 C |
| D15 | Wall box lifts off its plate to charge | Proposed | No radiator has a socket nearby |
| D16 | A simple board that takes plug-in modules: FireBeetle 2 ESP32-C6, DRV8833 and SHT40 | Agreed | No bare chips to solder. It can be ordered bare or etched at home, and a dead module can be swapped |
| D17 | One-time fuse and a heat cut-off for the wall box, printed in ordinary PETG | Agreed | Battery safety review. Flame-retardant (V-0) PETG was dropped on 2026-12-24: ordinary PETG is already in stock. It keeps burning once lit, so charge on a surface that can't burn, and stay nearby |

## Rejected

| Option | Why |
|---|---|
| 28BYJ-48 stepper, direct drive | About 0.4x the torque needed. A 5:1 gear gives 1.5x, but adds bulk, and lost steps go unnoticed |
| NEMA 17 + TMC2209, as in the blinds | Looked at twice. About 130 g and 50 mm square on a plastic adapter. Needs about 4:1 gearing, and a booster because the driver needs 4.75 V. Saves about 4 GBP a radiator at best |
| Tr8x8 lead screw | Back-drives, so the motor would need constant holding current |
| Zigbee | ESPHome cannot present a thermostat or valve over it |
| Wi-Fi | On battery it is either slow to respond or flat within days |
| Custom turned brass parts | Three per head, each needing a machine shop |
| Battery in the head | Heat, bulk, and the same awkward recharging as today |
| Round touch screen (Waveshare ESP32-C6-Touch-LCD-1.28) | 18.80 GBP a radiator, plus leads and a separate room sensor. The drawings are in the git history at `49c9747` |
| One custom board, fully assembled by JLCPCB | 80-94 GBP to try two, and an untested charger circuit. It did have a battery temperature probe and a charge time limit, which the modules lack. In the git history at `d16c264` |
| One 21700 cell | Twice the life, and tougher, but needs contacts, a holder and a fuse wired by hand |
| Four AA batteries in the wall box | Turned down. Cheaper and no charging, but still batteries to swap, and a bigger box |

## Open questions

| # | Question | Affects |
|---|---|---|
| Q1 | What does a sleepy Thread device really draw? | Battery size, whether D6 stands |
| Q2 | How much push can the plastic adapter take before it slips? | Motor force limit |
| Q4 | Can the dead Tuya head supply an M30 nut and gears? | First rig |
| Q6 | What should a valve do when its battery is flat, and is there a boiler bypass if all valves shut? | Frost and boiler protection |

## Answered

- **Sockets:** none convenient at any radiator (2026-12-24).
- **Valves:** they look like Danfoss RA, all with the same clamp-on M30 adapter
  (2026-12-24).
- **Parts:** some ESP32 boards in stock, no motor encoders; happy to buy.
