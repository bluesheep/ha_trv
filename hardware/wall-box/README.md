# Wall box board

**Status: revision A, never made or tested.** Have someone who knows lithium cells check the
schematic before ordering, and test a board on a current-limited bench supply before fitting a cell.

![The board from the parts side](../../docs/images/wall-box-board.png)

A 60 × 47.5 mm, two-layer board that sits between the Waveshare ESP32-C6-Touch-LCD-1.28, the 21700
cell and the valve head. The factory fits the small parts; everything else plugs in.
The [schematic](wall-box-schematic.pdf) is grouped by job.

## Plugs

| Ref | Goes to | Type | Pins |
|---|---|---|---|
| J1 | Cell, through its fuse and 45 °C cut-off | JST PH, 2-way | 1 +, 2 − |
| J2 | Screen board BAT socket | JST GH, 2-way | 1 −, 2 + |
| J3 | Screen board 12-way socket | JST SH, 12-way | Same numbers as the screen board |
| J4 | Valve head | RJ45, **not Ethernet** | 1 M+, 2 M−, 3 ENC A, 4 ENC B, 5 3.3 V, 6 GND, 7 pipe sensor, 8 GND |
| J5 | Room sensor (SHT4x) | JST SH, 4-way | Qwiic / STEMMA QT order |

- The J2 and J3 cables must join pin 1 to pin 1. Many ready-made cables are reversed.
- Plug colours vary between sellers. Check + and − with a meter before connecting a cell.
- J5 is always powered, so disable the power light on the sensor board or it will run the cell down.

## Motor current limit

| Bridge with solder | Limit |
|---|---|
| Nothing | 0.2 A (start here) |
| JP1 | 0.4 A |
| JP1 and JP2 | 0.6 A |

## Firmware notes

| Signal | Pin |
|---|---|
| Motor IN1, IN2 | IO1, IO2 |
| Enable: motor driver and head 3.3 V | IO16 (TXD) |
| Encoder A, B | IO3, IO17 (RXD) |
| Pipe sensor, 1-Wire | IO6 |
| I2C SDA, SCL (INA219 at 0x40) | IO18, IO8 |

- IO16 is the boot serial output, so the driver wakes briefly at every reset. Its inputs have
  internal pull-downs, so the motor should stay still. Check this on the first board.
- IO16 and IO17 can't be used for serial logging: use USB.
- IO6 is shared with the screen board's motion sensor. Leave that sensor's INT2 output off.

## Ordering from JLCPCB

The files are in `order/`. Part numbers, stock and chip pin orders were checked on 24 December 2026.

1. Upload `wall-box-gerbers.zip`. Two layers, 1.6 mm, other options at their defaults.
2. Turn on assembly for the top side, then add `bom.csv` and `placement.csv`.
3. **Check every part's rotation in the preview.** KiCad and JLCPCB disagree on the zero angle for
   some parts. The dot on U1, U2 and U3 must match the triangle on the board, and the sockets must
   face outwards.
4. J1 and J4 are through-hole parts. JLCPCB can fit them for a hand-soldering fee.

Rough cost for ten, before postage and VAT, from JLCPCB's prices that day: about 50 USD of parts and
40 USD of assembly fees, plus the bare boards. The fees hardly fall for a smaller order.

## First power-up

1. Look for solder bridges, and measure from J1 + to J1 −: it must not be a short.
2. Feed J1 from a bench supply at 3.7 V, limited to 0.1 A, with nothing else plugged in. The current
   should settle near zero.
3. Check J2: pin 2 should be + and pin 1 −.
4. Add the screen board and check its 3.3 V, then the valve head. Leave JP1 and JP2 open.
5. Fit a cell only after all of that, with the wiring checked by someone who knows lithium cells.

## Files

| File | What it is |
|---|---|
| `circuit.py` | Every part and connection. Edit this first |
| `make_schematic.py` | Writes `wall-box.kicad_sch` |
| `make_board.py` | Places parts, adds the routing from `wall-box.ses`, checks the result (`drc.txt`) |
| `wall-box.pretty/` | The RJ45 socket's hole pattern, from Connfly's drawing |
| `make_order_files.py` | Writes `order/`: Gerbers, parts list and placement for JLCPCB |

Made with KiCad 7. Rebuild from this folder:

```bash
python3 make_schematic.py && /usr/bin/python3 make_board.py && /usr/bin/python3 make_order_files.py
```
