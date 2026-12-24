# Costs

Prices in GBP including VAT, from search results on 24 December 2026. The shops' own
pages could not be opened, so **check price and stock before ordering**. 1 GBP was
about 1.277 USD.

| | One radiator | Eight radiators |
|---|---|---|
| Wall box parts | 162-178 | 365-383 |
| Valve head parts | 38-50 | 201-213 |
| Shared small parts and delivery | 57-84 | 74-114 |
| **Total** | **257-312** | **640-710**, about 80-89 each |
| Radio and motor tests, bought once | 70-77 | the same |

The first one is dear because it carries whole spools, packs and a minimum board
order. Tools are not included. A Nordic PPK2 for the sleep-current test is about
94-109.

## Wall box

| Item | For one | Cost for one | Cost for eight | Notes |
|---|---|---|---|---|
| Circuit board, fully assembled (JLCPCB) | 2 of 5 | 80.00-94.00 | 141.00-155.00 | Estimate, see below. Two are fitted with parts, as that is the minimum. Ten for eight radiators |
| [Protected EVE 21700, button top](https://battery101.co.uk/products/eve-21700-5000mah-3-6v-li-ion-button-top-with-protection) | 1 | 9.65 | 77.20 | About 21 x 76 mm. Button height not stated |
| [Thin-film 10 k thermistor, B3950](https://coolcomponents.co.uk/products/ultra-thin-10k-thermistor-b3950-ntc) | 1 | 1.99 | 15.92 | Goes on the cell. Comes without a plug |
| JST XH 2-pin leads, for the thermistor | 1 | 1.00-3.00 | 4.00-8.00 | My estimate |
| [KSD9700 cut-off, 45 C, normally closed](https://www.ebay.co.uk/itm/164312839219) | 1 | 6.49 | 51.92 | Marketplace price; pack size not confirmed |
| [1 A PICO II fuse](https://uk.farnell.com/littelfuse/0251001-mat1l/fuse-quick-blow-1a/dp/9921974) | 3 | 2.85 | 9.49 | Breaks 50 A AC, 300 A DC |
| [JST PH lead](https://thepihut.com/products/jst-ph-2-pin-cable-female-connector-150mm) | 2 | 1.60 | 7.20 | Old price. Check it is 22 AWG |
| [12 x 12 mm battery contacts, 15 sets](https://www.ebay.co.uk/itm/186656234625) | 1 pack | 4.58 | 4.58 | Solder tag not confirmed |
| [Prusament PETG V0, 1 kg](https://www.3djake.uk/prusa/prusament-petg-v0-natural-nfc) | 1 spool | 54.00 | 54.00 | One spool should do all eight |

## Valve head

| Item | For one | Cost for one | Cost for eight | Notes |
|---|---|---|---|---|
| [DFRobot FIT0486 motor with encoder](https://thepihut.com/products/micro-metal-geared-motor-w-encoder-6v-52rpm-298-1) | 1 | 11.50 | 92.00 | See below |
| [DS18B20 pipe sensor](https://thepihut.com/collections/temperature-sensors/products/ds18b20-one-wire-digital-temperature-sensor) | 1 | 7.00 | 56.00 | Optional |
| [RJ45 breakout](https://thepihut.com/products/rj45-breakout-horizontal) | 1 | 3.48 | 27.84 | The head has room for 21 x 13.6 mm. Size not confirmed |
| [Flat white Cat6 lead, 2 m](https://www.kenable.co.uk/networking/network-patch-cables/ethernet-cat6-patch-cables/flat-cat6-ethernet-lan-patch-cable-low-profile-gigabit-rj45-2m-white-007017) | 1 | 1.26 | 10.08 | 32 AWG |
| [3 mm wheel collars, pack of 10](https://www.rapidonline.com/modelcraft-10434-shaft-collar-3mm-with-grub-screw-pack-10-50-9084) | 1 pack | 3.66-3.78 | 3.66-3.78 |  |
| [PETG, 1 kg](https://www.3djake.uk/3d-printer-filaments/white-3d-printing-petg-filaments) | 1 spool | 11.05-23.00 | 11.05-23.00 | Nothing if you have some |

## Shared

| Item | For one | Cost for one | Cost for eight | Notes |
|---|---|---|---|---|
| [Heat-set insert kit, M2 to M6](https://www.amazon.co.uk/heat-set-threaded-inserts/s?k=heat+set+threaded+inserts) | 1 kit | 11.98 | 11.98 | Check the M5 is 5.8 mm long |
| Screws, steel ball and nuts |  | 8.00-12.00 | 16.00-24.00 | My estimate |
| Silicone wire, heat pad, tapes, heat-shrink, wall fixings |  | 12.00-20.00 | 16.00-28.00 | My estimate. Less if you have some |
| Delivery from about seven shops |  | 25.00-40.00 | 30.00-50.00 | My estimate |

## Radio and motor tests

| Item | Cost | Notes |
|---|---|---|
| Home Assistant Connect ZBT-2 | 37.80-39.00 | Listed as out of stock in late November |
| [FireBeetle 2 ESP32-C6](https://thepihut.com/products/firebeetle-2-esp32-c6-iot-development-board), two | 14.20 |  |
| 21700 holder with lead | 5.00-8.00 | No clean UK listing found |
| DRV8833 and INA219 modules, for the motor rig | 12.53-15.40 | The Pi Hut |

The radio test also needs one 21700 cell, which can move to the first wall box. The motor
rig's motor, collar, inserts and lead are the ones in the valve head table. The rig needs a
second RJ45 breakout, about 3.50.

## Points to watch

- **Cell:** the cheaper Ampsplus 21700 (8.39 at Ecolux) is described as protected in a 2020
  test, but Ampsplus's own page now lists no protection circuit. Do not use it unless the
  seller confirms that it has one.
- **Cell length:** the box is drawn for a 76 mm cell. Measure yours and set the length in the
  back tray, which allows up to 77 mm.
- **Motor:** DFRobot rates the FIT0486 at 2.0 kg.cm, with a limit of 2.8, at 6 V. That is under
  the 3 kg.cm stall target, and it will give less from a 3.7 V cell. The design push needs about
  0.8 kg.cm. The Adafruit 4641 (12.00) is rated at only 1.15. Buy one motor and test it, and
  check its size and that its encoder runs from 3.3 V, before buying eight.

## Ways to spend less

- **Pipe sensor:** leave it out, or buy bare DS18B20 chips and make the leads. Saves about
  4-7 a radiator.
- **Circuit board:** much of the cost is fixed fees and delivery, so order all of them at once,
  after one has been tested. Testing first adds a second order, about 80-94.
- **Heat cut-off:** 6.49 is for one from a marketplace. Look for a pack.
- **V0 filament:** eight boxes use about 650 g of the 1 kg spool.

## How the board was estimated

| USD | 2 assembled | 5 assembled | 10 assembled |
|---|---|---|---|
| Parts, at JLCPCB's prices | 26.23 | 50.77 | 86.93 |
| Setup and stencil | 9.71 | 9.71 | 9.71 |
| Twelve extended part types at 3.07 | 36.84 | 36.84 | 36.84 |
| Hand soldering | 3.58 | 3.58 | 3.58 |
| Bare boards (five, five, ten) | 4 | 4 | about 8 |
| **Before delivery and VAT** | **80** | **105** | **145** |

Delivery is taken as 5-20 USD, then 20% VAT. The fees come from
[third-party](https://github.com/johnf/esphome-beehive/issues/62) reports, so JLCPCB's own
quote may differ. Uploading the files gives an exact price without ordering.
