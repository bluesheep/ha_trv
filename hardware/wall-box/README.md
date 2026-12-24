# Wall box board

**Status: revision C, never made or tested.** Have someone who knows lithium batteries check the
schematic before you build one, and test the board on a current-limited bench supply before you
connect a battery.

![The board from the parts side](../../docs/images/wall-box-board.png)

A simple carrier board, 93.3 × 56.3 mm, that three bought modules plug into. Every part on it has
legs, so there are no chips to solder. Expect about 120 solder joints. The [schematic](wall-box-schematic.pdf) is grouped by job.

| Module | Job | Plugs into |
|---|---|---|
| DFRobot FireBeetle 2 ESP32-C6 (DFR1075) | Radio, USB-C, charger, 3.3 V supply | J5, J6 |
| Adafruit DRV8833 (3297) | Motor driver | J7, J8 |
| Adafruit SHT40 (4885) | Room sensor | J9 |

Other makers' versions of these have different pins, and won't fit.

## Make it or order it

| | Order bare boards | Etch at home |
|---|---|---|
| File | `order/wall-box-gerbers.zip` | `order/etch-back.pdf` and `order/wire-links.pdf` |
| Settings | Two layers, 1.6 mm, no assembly, the rest at default | Single-sided, 1.6 mm. Print at 100%, and check that the board measures 93.3 mm wide |
| Extra work | None | Drill about 150 holes, fit 12 wire links |

**To etch it:** `etch-back.pdf` is drawn as seen through the board from the parts side. That is the
right way round for toner transfer, where the print goes face down on the copper. For any other
method, check that J1's + pad ends up on the correct side before you etch.

- **Links:** the lines on `wire-links.pdf` are the 12 links, drawn from the parts side. Use insulated
  wire and solder it at the back. One link also has a joint part-way along. Two of them pass where the
  RJ45 socket sits, so lead those round it.
- **Holes:** 0.8 mm for resistors, F1, Q1, C1, C2 and J1. 0.9 mm for the lights, links, J4's pins and
  the J2 and J3 wires. 1.0 mm for the module sockets and F2, and 1.1 mm for the buttons. Then 2.2 mm
  for the J2 and J3 leads, 2.7 mm for the three screws and 3.25 mm for J4's two pegs.
- **Etchant:** ferric chloride burns skin and stains. Wear gloves and goggles, and take the waste to
  the tip. Don't breathe the dust from drilling.
- **Afterwards:** check every track for breaks and shorts with a meter. A home-made board has no
  coating to stop solder bridging between tracks.

Parts are listed in `order/parts.csv`. The order to fit them is in the
[3D model's](https://claude.ai/artifact/DZ1JzVL4qfaxabC4Fq4RTd) Build it tab.

## Before you fit the modules

1. **Motor driver:** remove its own resistor marked A. AS to GND must then read open. Otherwise the
   motor can draw 1 A.
2. **FireBeetle:** solder its pins so that they point out of the side with the chips, because it plugs
   in face down.
3. **First firmware:** load it over USB before fitting, as the BOOT button is hidden afterwards.

## Connections

| Ref | Goes to | Pins |
|---|---|---|
| J1 POUCH | Battery, JST PH plug | + and − as printed |
| J2 FIREBEETLE | Short lead to the FireBeetle's battery socket | + and − as printed |
| J3 45C CUT-OFF | KSD9700 leads | Either way round |
| J4 VALVE HEAD | RJ45, **not Ethernet** | 1 M+, 2 M−, 3 ENC A, 4 ENC B, 5 3.3 V, 6 GND, 7 pipe sensor, 8 GND |

- Plug colours vary between sellers. Check + and − with a meter before you connect a battery.
- **Battery − is not GND.** The FireBeetle's guard against a reversed battery sits between them, so
  don't join them.
- Never plug J4 into network equipment.

## Charging

The FireBeetle's own charger does this, at about 0.54 A. An empty 2000 mAh pouch takes about 5 hours.

- **It can't sense heat or cold, and has no time limit.** Its temperature input is wired to ground.
- What is left is the 1 A fuse, the 45 °C cut-off and the pouch's own protection circuit. The cut-off
  only senses heat where it touches.
- Charge it off the wall, on a surface that can't burn, while you are nearby. Unplug it if the charge
  light is still on after about 6 hours.

## Motor current limit

0.2 V divided by R9, set in hardware.

| R9 | Limit | Current signal on IO2 |
|---|---|---|
| 1 Ω (start here) | 0.2 A | 1 V per amp |
| 0.47 Ω | 0.43 A | 0.47 V per amp |

## Firmware notes

| Signal | Pin |
|---|---|
| Motor IN1, IN2 | IO7, IO6 |
| Motor driver on (high = on) | IO15, shared with the FireBeetle's own light |
| Motor current | IO2 |
| Encoder A, B | IO14, IO4 |
| Pipe sensor, 1-Wire | IO3 |
| Head and room sensor 3.3 V (**low = on**) | IO18 |
| Battery voltage, halved | IO0, on the FireBeetle itself |
| Buttons + and − (low = pressed, need pull-ups on) | IO5, IO1 |
| Red light, white light (high = on) | IO21, IO22 |
| I2C SDA, SCL (SHT40 at 0x44) | IO19, IO20 |

- The motor needs a time limit in firmware, for when the encoder or the lead fails.
- The room sensor module draws about 0.2 mA all the time, so switch it on only for a reading.
- Turn the I2C and encoder pins' pull-ups off while IO18 is off, or they will feed the sensor and head.

## First power-up

1. With no modules, pouch or USB: J1 + to J2 + must read under 1 Ω, through the fuse and cut-off.
   J1 + to J1 −, and J1 − to GND, must both read open.
2. Fit the modules. Feed J1 from a bench supply at 3.8 V, limited to 0.5 A, with **no USB plugged in**.
3. Test the buttons, lights, sensor and motor.
4. Have the wiring checked by someone who knows lithium batteries. Only then plug in the pouch.
5. Stay with it for the whole first charge, on a surface that can't burn.

## Files

| File | What it is |
|---|---|
| `circuit.py` | Every part and connection. Edit this first |
| `make_schematic.py` | Writes `wall-box.kicad_sch` |
| `make_board.py` | Places parts, adds the routing from `routes.txt`, checks the result (`drc.txt`) |
| `route.cpp` | Finds the routing again after a part moves. How to run it is at the top of `make_board.py` |
| `wall-box.pretty/` | The RJ45 socket, from its maker's drawing |
| `make_order_files.py` | Writes `order/` |

`drc.txt` has no clearance, short or connection errors. It lists seven parts that KiCad calls too
close together, which fit by their makers' sizes, and five label warnings.

Made with KiCad 7. Rebuild from this folder:

```bash
python3 make_schematic.py && /usr/bin/python3 make_board.py && /usr/bin/python3 make_order_files.py
```

Earlier boards are in the git history: revision B, fully assembled by JLCPCB, at `d16c264`, and
revision A, for a Waveshare touch screen board, at `49c9747`.
