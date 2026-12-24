# Shopping list: one prototype

Buy for one radiator only. [Costs](costs.md) has prices, shops and totals. "Any" means the specification matters, not the brand.

## Radio test

| Item | Qty | Notes |
|---|---|---|
| Home Assistant Connect ZBT-2 | 1 | About 38 GBP; reported out of stock at The Pi Hut in late November. Use it for Thread only |
| DFRobot FireBeetle 2 ESP32-C6 | 2 | About 6-7 GBP at [The Pi Hut](https://thepihut.com/products/firebeetle-2-esp32-c6-iot-development-board). Has a battery charger; 16 uA deep sleep claimed. The second is a mains-powered relay |
| Protected 21700 cell, 5000 mAh | 1 | A reputable UK seller, not a marketplace |
| 21700 holder with lead | 1 | **Check polarity against the board's socket** before connecting |

## Motor rig

| Item | Qty | Notes |
|---|---|---|
| N20 motor with encoder, 6 V, about 298:1 | 2 | Stated stall torque of at least 3 kg.cm. Encoder must run at 3.3 V. The best UK one found falls a little short: see [Costs](costs.md) |
| DRV8833 motor driver module | 1 | Any |
| INA219 current sensor module | 1 | Any |
| M5 x 20 hex screw, M5 thin nut, 4 mm steel ball, M8 x 6 flat-ended grub screw | 1 of each | The pushing parts. The full list of small screws is in the 3D model |
| M5 heat-set insert, 5.8 mm long | 2 | For a 6.4 mm hole. One is for practice |
| M2.5 heat-set inserts, up to 5.7 mm long | 4 | For a 3.6 mm hole. One is for practice |
| 3 mm model wheel collar, 8 x 5 mm, M3 screw | 1 | Such as [Modelcraft 10434](https://www.rapidonline.com/modelcraft-10434-shaft-collar-3mm-with-grub-screw-pack-10-50-9084), a pack of 10 |
| M3 x 5 grub screw | 1 | Replaces the wheel collar's own, which may be too short |
| PETG filament | About 100 g | Shell in white, the rest in any colour |
| DS18B20 temperature sensor | 1 | For the pipe |
| RJ45 breakout board | 2 | One for each end |
| Flat white Cat6 lead, 2 m | 1 | |

## Screen

| Item | Qty | Notes |
|---|---|---|
| [Waveshare ESP32-C6-Touch-LCD-1.28](https://www.waveshare.com/esp32-c6-touch-lcd-1.28.htm) | 1 | 20-25 USD. Can wait until the radio test passes |

## Wall box

The full list, including screws, inserts and wire, is in the 3D model's Build it
tab. Buy the screen board first and measure its thickness.

| Item | Qty | Notes |
|---|---|---|
| Protected 21700 cell, raised button, about 75 mm | 1 | The radio test cell will do. The button must stand out more than 1.2 mm |
| Wall box circuit board, assembled | 1 | [Order files and steps](../hardware/wall-box/README.md). Have it checked first |
| KSD9700 thermal cut-off, 45 C, normally closed | 1 | No more than 8 mm wide and 4 mm thick. Also sold normally open, which won't work |
| 1 A fast axial wire fuse | 3 | One in use, two spare. Must break at least 50 A |
| Adafruit SHT41 or SHT45 breakout, STEMMA QT | 1 | The sensor corner is drawn round this one. Turn off its power light |
| JST PH 2-pin plug with 150 mm leads, 22 AWG | 2 | One for the cell, one for testing. Colours vary, so go by the + on the board |
| 2-pin GH1.25 lead, plugs both ends, 100 mm | 1 | Pin 1 to pin 1. Try it in the screen board before buying more |
| 12-way SH1.0 lead, plugs both ends, 100 mm | 1 | Pin 1 to pin 1. Many are sold reversed |
| 4-way SH1.0 lead (Qwiic or STEMMA QT), 100 mm | 1 | Room sensor |
| V-0 PETG filament | 1 spool | Such as Prusament PETG V0 |

## Tools

- Calipers and a luggage scale, for the valve measurements.
- A meter that can log microamps, such as a Nordic PPK2, for the radio test. An
  INA219 cannot resolve currents this small.
