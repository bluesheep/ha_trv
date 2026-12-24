# Shopping list: one prototype

Buy for one radiator only. Prices are from search results on 2026-12-24 and need
checking. "Any" means the specification matters, not the brand.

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
| N20 motor with encoder, 6 V, about 298:1 | 2 | Stated stall torque of at least 3 kg.cm. Encoder must run at 3.3 V |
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

## Tools

- Calipers and a luggage scale, for the valve measurements.
- A meter that can log microamps, such as a Nordic PPK2, for the radio test. An
  INA219 cannot resolve currents this small.
