# Shopping list: one prototype

Buy for one radiator only. [Costs](costs.md) has prices, shops and totals. "Any" means the specification matters, not the brand.

## Radio test

| Item | Qty | Notes |
|---|---|---|
| Home Assistant Connect ZBT-2 | 1 | About 38 GBP; reported out of stock at The Pi Hut in late November. Use it for Thread only |
| DFRobot FireBeetle 2 ESP32-C6 | 2 | About 6-7 GBP at [The Pi Hut](https://thepihut.com/products/firebeetle-2-esp32-c6-iot-development-board). 16 uA deep sleep claimed. One goes on into the first wall box, and the other is a mains-powered relay |
| Protected 2000 mAh LiPo pouch, 60 x 38 x 8 mm, JST PH plug | 1 | Such as [The Pi Hut's](https://thepihut.com/products/2000mah-3-7v-lipo-battery). **Check + and - with a meter** before connecting. It goes on into the first wall box |

## Motor rig

| Item | Qty | Notes |
|---|---|---|
| N20 motor with encoder, 6 V, about 298:1 | 2 | Stated stall torque of at least 3 kg.cm. Encoder must run at 3.3 V. The best UK one found falls a little short: see [Costs](costs.md) |
| Adafruit DRV8833 module (3297) | 1 | Goes on into the first wall box |
| INA219 current sensor module | 1 | Any |
| M5 x 20 hex screw, M5 thin nut, 4 mm steel ball, M8 x 6 flat-ended grub screw | 1 of each | The pushing parts. The full list of small screws is in the 3D model |
| M5 heat-set insert, 5.8 mm long | 2 | For a 6.4 mm hole. One is for practice |
| M2.5 heat-set inserts, up to 5.7 mm long | 4 | For a 3.6 mm hole. One is for practice |
| 3 mm model wheel collar, 8 x 5 mm, M3 screw | 1 | Such as [Modelcraft 10434](https://www.rapidonline.com/modelcraft-10434-shaft-collar-3mm-with-grub-screw-pack-10-50-9084), a pack of 10 |
| M3 x 5 grub screw | 1 | Replaces the wheel collar's own, which may be too short |
| PETG filament | About 100 g | Shell in white, the rest in any colour |
| DS18B20 temperature sensor | 1 | Optional. Try one before buying more |
| RJ45 breakout board | 2 | One for each end |
| Flat white Cat6 lead, 2 m | 1 | |

## Wall box

The full list, including screws, inserts and wire, is in the 3D model's Build it
tab. The board's own parts are in [parts.csv](../hardware/wall-box/order/parts.csv).

| Item | Qty | Notes |
|---|---|---|
| Carrier board, bare | 1 | [Order it or etch it](../hardware/wall-box/README.md). Have the circuit checked first |
| FireBeetle, pouch, Adafruit DRV8833 | 1 of each | From the two tests above. The pouch must be no more than 61 x 38.3 x 9 mm |
| Adafruit SHT40 module (4885) | 1 | Other makes have different pins |
| Pin sockets, 2.54 mm, 8.5 mm high: 18, 14, 8, 6 and 5-way | 1 of each | Taller ones won't fit |
| RJ45 jack, Connfly DS1128-05 or Amphenol 54602-908LF | 1 | Other jacks have different legs |
| KSD9700 thermal cut-off, 45 C, normally closed | 1 | No more than 8 mm wide and 3.6 mm thick. Also sold normally open, which won't work |
| 1 A fast axial wire fuse, Littelfuse 0251001 | 2 | One in use, one spare |
| JST PH 2-pin plug with 100 mm leads, 22 or 24 AWG | 2 | One for the FireBeetle, one for testing. Colours vary, so go by the + on the board |
| Ordinary PETG filament | About 125 g | Already in stock |

## Tools

- Calipers and a luggage scale, for the valve measurements.
- A meter that can log microamps, such as a Nordic PPK2, for the radio test. An
  INA219 cannot resolve currents this small.
