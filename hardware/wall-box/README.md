# Wall box board

**Status: revision B, never made or tested.** Have someone who knows lithium cells check the
schematic before ordering, and test a board on a current-limited bench supply before fitting a cell.

![The board from the parts side](../../docs/images/wall-box-board.png)

One 90 × 34 mm, two-layer board holds everything in the wall box except the 21700 cell: the
ESP32-C6 radio module, charger, 3.3 V supply, room sensor, motor driver, two buttons and two lights.
JLCPCB fits every part, so there are no chips to solder. The radio's antenna hangs 6 mm past the
left edge. The [schematic](wall-box-schematic.pdf) is grouped by job.

## Plugs

| Ref | Goes to | Type | Pins |
|---|---|---|---|
| J1 CELL | Cell, through its fuse and 45 °C cut-off | JST PH, 2-way | 1 +, 2 − |
| J2 | USB-C, for charging and firmware | | |
| J3 PROBE | 10 kΩ NTC (B3950) taped to the cell | JST XH, 2-way | Either way round |
| J4 | Valve head | RJ45, **not Ethernet** | 1 M+, 2 M−, 3 ENC A, 4 ENC B, 5 3.3 V, 6 GND, 7 pipe sensor, 8 GND |

- J1 and J3 are different sizes so that the cell can't go in the probe socket.
- Plug colours vary between sellers. Check + and − with a meter before connecting a cell.
- Never plug J4 into network equipment.

## Charging

U2 is a BQ24072. All figures are from its datasheet, not measured.

| Setting | Value | Set by |
|---|---|---|
| Charge current | about 0.74 A | R5, 890 / 1200 |
| USB input limit | about 1.07 A | R4, 1610 / 1500 |
| Time limit | about 9 hours (6.8 to 11.3) | R6, 10 × 48 s × 68 |
| Pauses when hot | about 47 °C at the probe | J3 probe |
| Pauses when cold | about 3 °C at the probe | J3 probe |

- An empty cell takes roughly 7 to 8 hours. If the time limit comes first, unplug and plug in again.
- With no probe fitted it doesn't charge. With the probe shorted it doesn't charge either.
- U2 makes about 1 W of heat while charging, so ignore the room temperature until an hour or so after.
- Q1 blocks a cell fitted backwards, but only while USB is unplugged.

## Motor current limit

| Bridge with solder | Limit |
|---|---|
| Nothing | 0.2 A (start here) |
| JP1 | 0.4 A |
| JP1 and JP2 | 0.6 A |

## Firmware notes

| Signal | Pin |
|---|---|
| Motor IN1, IN2 | IO20, IO21 |
| Enable: motor driver and head 3.3 V | IO22 |
| Motor current: 1 V per amp with JP1 and JP2 open | IO1 |
| Encoder A, B | IO2, IO3 |
| Pipe sensor, 1-Wire | IO5 |
| Cell voltage, halved | IO0 |
| Charging, USB present (low = yes, needs pull-ups on) | IO6, IO7 |
| Buttons + and − (low = pressed) | IO23, IO9 |
| Red light, white light (high = on) | IO10, IO11 |
| I2C SDA, SCL (SHT40 at 0x44) | IO18, IO19 |

- The motor needs a time limit in firmware, for when the encoder or the lead fails.
- With JP1 closed the current signal is 0.5 V per amp, and with both closed 0.33 V per amp.
- To load the first firmware, hold **−** while plugging in USB. Serial logging is over USB; the TX and
  RX pads are a fallback.

## Ordering from JLCPCB

The files are in `order/`. Part numbers and stock were checked on 24 December 2026, and pin orders
against the datasheets.

1. Upload `wall-box-gerbers.zip`. Two layers, 1.6 mm, other options at their defaults.
2. Turn on assembly for the top side, then add `bom.csv` and `placement.csv`.
3. **Check every part's rotation in the preview.** KiCad and JLCPCB disagree on the zero angle for
   some parts. The dots on U2, U4, U5, U6 and U7 must match the triangles on the board, U1's antenna
   must hang off the left edge, and the sockets must face the lower edge.
4. J1, J3 and J4 are through-hole parts, fitted for a hand-soldering fee.
5. Ask for no board wash, or for the room sensor to be protected: washing can spoil U7.

Prices are in [costs.md](../../docs/costs.md).

## First power-up

1. Look for solder bridges, and measure from J1 + to J1 −: it must not be a short.
2. Feed J1 from a bench supply at 3.7 V, limited to 0.1 A, with nothing else plugged in. Check for
   3.3 V across C5.
3. Remove the supply. Plug in USB alone and load the firmware.
4. Plug in the valve head and test the motor. Leave JP1 and JP2 open.
5. Test charging only after all of that, with the wiring checked by someone who knows lithium cells.
   Stay with it for the whole first charge, on a surface that can't burn. Unplug the probe to see that
   charging stops, then warm the probe and see that it pauses.

## Files

| File | What it is |
|---|---|
| `circuit.py` | Every part and connection. Edit this first |
| `make_schematic.py` | Writes `wall-box.kicad_sch` |
| `make_board.py` | Places parts, adds the routing from `routes.txt`, checks the result (`drc.txt`) |
| `route.cpp` | Finds the routing again after a part moves. How to run it is at the top of `make_board.py` |
| `wall-box.pretty/`, `wall-box.kicad_sym` | The radio module and RJ45 socket, from their makers' drawings |
| `make_order_files.py` | Writes `order/`: Gerbers, parts list and placement for JLCPCB |

Made with KiCad 7. Rebuild from this folder:

```bash
python3 make_schematic.py && /usr/bin/python3 make_board.py && /usr/bin/python3 make_order_files.py
```

Revision A, which used a Waveshare touch screen board, is in the git history at `49c9747`.
