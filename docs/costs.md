# Costs

Prices in GBP including VAT, from search results on 24 December 2026. The shops' own
pages could not be opened, so **check price and stock before ordering**. 1 GBP was
about 1.277 USD.

| | One radiator | Eight radiators |
|---|---|---|
| Wall box parts | 52-68 | 339-383 |
| Valve head parts | 27 | 141 |
| Shared small parts and delivery | 57-84 | 74-114 |
| **Total** | **136-179** | **554-638**, about 69-80 each |
| Radio and motor tests, bought once | 52-56 | the same |

The first one is dear because it carries whole packs and more delivery. Ordinary PETG is
already in stock: eight sets need about 1.8 kg. Tools are not included. A Nordic PPK2 for the sleep-current
test is about 94-109.

## Wall box

| Item | For one | Cost for one | Cost for eight | Notes |
|---|---|---|---|---|
| [FireBeetle 2 ESP32-C6](https://thepihut.com/products/firebeetle-2-esp32-c6-iot-development-board) | 1 | 7.10 | 56.80 | Radio, charger, 3.3 V supply |
| [Adafruit DRV8833](https://thepihut.com/products/adafruit-drv8833-dc-stepper-motor-driver-breakout-board?variant=27740405841) | 1 | 5.80 | 46.40 | Motor driver |
| [Adafruit SHT40](https://thepihut.com/collections/adafruit/products/adafruit-sensirion-sht40-temperature-humidity-sensor-stemma-qt-qwiic) | 1 | 5.70 | 45.60 | Room sensor |
| [2000 mAh LiPo pouch](https://thepihut.com/products/2000mah-3-7v-lipo-battery) | 1 | 11.10 | 88.80 | 60 x 38 x 8 mm. Built-in protection |
| Bare carrier boards, delivered | 5 | 9.00-23.00 | 17.00-45.00 | My estimate. The eight-radiator price is for two small orders, one to test first |
| RJ45 jack, sockets, buttons, lights and other small parts | 1 set | 2.00-4.00 | 16.00-32.00 | My estimate |
| [KSD9700 cut-off, 45 C, normally closed](https://www.ebay.co.uk/itm/164312839219) | 1 | 6.49 | 51.92 | Marketplace price; pack size not confirmed |
| [1 A PICO II fuse](https://uk.farnell.com/littelfuse/0251001-mat1l/fuse-quick-blow-1a/dp/9921974) | 3 | 2.85 | 9.49 | With spares |
| [JST PH lead](https://thepihut.com/products/jst-ph-2-pin-cable-female-connector-150mm) | 2 | 1.60 | 7.20 | Old price. One is only for testing |

## Valve head

| Item | For one | Cost for one | Cost for eight | Notes |
|---|---|---|---|---|
| [DFRobot FIT0486 motor with encoder](https://thepihut.com/products/micro-metal-geared-motor-w-encoder-6v-52rpm-298-1) | 1 | 11.50 | 92.00 | See below |
| [DS18B20 pipe sensor](https://thepihut.com/collections/temperature-sensors/products/ds18b20-one-wire-digital-temperature-sensor) | 1 | 7.00 | 7.00 | Optional. Priced for one to try. All eight would add about 49 |
| [RJ45 breakout](https://thepihut.com/products/rj45-breakout-horizontal) | 1 | 3.48 | 27.84 | The head has room for 21 x 13.6 mm. Size not confirmed |
| [Flat white Cat6 lead, 2 m](https://www.kenable.co.uk/networking/network-patch-cables/ethernet-cat6-patch-cables/flat-cat6-ethernet-lan-patch-cable-low-profile-gigabit-rj45-2m-white-007017) | 1 | 1.26 | 10.08 | 32 AWG |
| [3 mm wheel collars, pack of 10](https://www.rapidonline.com/modelcraft-10434-shaft-collar-3mm-with-grub-screw-pack-10-50-9084) | 1 pack | 3.66-3.78 | 3.66-3.78 |  |

## Shared

| Item | For one | Cost for one | Cost for eight | Notes |
|---|---|---|---|---|
| [Heat-set insert kit, M2 to M6](https://www.amazon.co.uk/heat-set-threaded-inserts/s?k=heat+set+threaded+inserts) | 1 kit | 11.98 | 11.98 | Check the M5 is 5.8 mm long |
| Screws, steel ball and nuts |  | 8.00-12.00 | 16.00-24.00 | My estimate |
| Silicone wire, heat pad, tapes, heat-shrink, wall fixings |  | 12.00-20.00 | 16.00-28.00 | My estimate. Less if you have some |
| Delivery from several shops |  | 25.00-40.00 | 30.00-50.00 | My estimate |

## Radio and motor tests

| Item | Cost | Notes |
|---|---|---|
| Home Assistant Connect ZBT-2 | 37.80-39.00 | Listed as out of stock in late November |
| A second FireBeetle 2 ESP32-C6, as a relay | 7.10 |  |
| INA219 current sensor module, for the motor rig | 6.73-9.60 | The Pi Hut |

The tests also use the FireBeetle, pouch and motor driver listed for the first wall box, and
the motor, collar, inserts and lead listed for the first valve head. The rig needs a second
RJ45 breakout, about 3.50.

## Points to watch

- **Pouch:** sizes and plug polarity vary between sellers. The box takes up to 61 x 38.3 x 9 mm.
- **Modules:** unbranded driver and sensor modules are cheaper, but their pins differ, so they
  won't fit this board.
- **Motor:** DFRobot rates the FIT0486 at 2.0 kg.cm, with a limit of 2.8, at 6 V. That is under
  the 3 kg.cm stall target, and it will give less from a 3.7 V battery. The design push needs about
  0.8 kg.cm. The Adafruit 4641 (12.00) is rated at only 1.15. Buy one motor and test it, and
  check its size and that its encoder runs from 3.3 V, before buying eight.

## Ways to spend less

- **Etching the board:** saves little. Blank board, etchant and drill bits come to about
  20-30 (my guess), against 17-45 for bought boards.
- **Heat cut-off:** 6.49 is for one from a marketplace. Look for a pack.
- **Motor:** the same type can be cheaper from a marketplace, once one has passed the test.

For comparison, a Sonoff TRVZB is about 22-25 and an Aqara W600 about 42-50.
