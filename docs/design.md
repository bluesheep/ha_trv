# Design

## Requirements

| # | Requirement | How it is met |
|---|---|---|
| R1 | Report battery level | Fuel gauge in the wall box: percentage, voltage, charging state |
| R2 | Report valve position, 0-100% | Motor shaft encoder, scaled between the calibrated ends |
| R3 | Set valve position, 0-100% | Home Assistant `valve` entity with position, plus a `number` |
| R4 | Calibrate both ends | Automatic, from motor current; manual override available |
| R5 | Connect to Home Assistant | ESPHome |
| R6 | Stop batteries being a chore | Large rechargeable cells in the wall box, which lifts off to charge over USB-C about once a year |
| R7 | Hand-solderable or made by JLCPCB | Modules for the prototype, assembled PCB for the rollout |
| R8 | Respond quickly | Commands act within a few seconds, on battery |
| R9 | Local control | Round touch screen on the wall box |

Position is defined as **0% = valve shut, 100% = fully open**.

## Architecture

```
 radiator valve                                wall box, away from the heat
+------------------+   flat white Cat6 lead   +--------------------------------+
| motor + encoder  |==========================| ESP32-C6     motor driver      |
| lead screw       |   (8 wires, RJ45)        | 2 x 21700    USB-C charging    |
| pipe temp sensor |                          | temp/humidity  touch screen    |
+------------------+                          +--------------------------------+
                                                   | Thread
                                              border router
                                                   |
                                              Home Assistant (ESPHome)
```

Splitting the unit in two has these advantages over a one-piece TRV:

- The lithium cell stays away from the radiator.
- Room temperature is measured in the room instead of next to hot metal.
- The radio is clear of the radiator and pipework.
- The head has no battery or circuit board to house, so it can be small.
- One box can drive two heads, for rooms with two radiators.

### The cable

A flat Cat6 patch lead is thin, white, cheap and sold in every length. This is
**not Ethernet**. The box socket must be labelled, because a passive PoE
injector could damage the electronics.

| Pin | Use | Pin | Use |
|---|---|---|---|
| 1 | Motor + | 5 | 3.3 V |
| 2 | Motor - | 6 | Ground |
| 3 | Encoder A | 7 | 1-Wire (pipe temperature) |
| 4 | Encoder B | 8 | Ground |

## Valve head

### The valves it has to fit

Every radiator has this arrangement (photographed 2026-12-24):

| Existing head fitted | Head off, side | Head off, front |
|---|---|---|
| ![Tuya head screwed onto a clamp-on adapter](images/valve-with-tuya-head.jpg) | ![Side view of the adapter's thread, brass gland and thin pin](images/valve-adapter-side.jpg) | ![Front view of the adapter, preset ring, gland and pin](images/valve-adapter-front.jpg) |

Sizes scaled from the side photo, taking the thread as 30 mm. Perspective makes
them rough, so measure before printing anything that has to fit:

| Feature | Estimate |
|---|---|
| Pin diameter | 2.1 mm |
| Pin, released, beyond the brass gland | 5.6 mm |
| Pin tip, released, beyond the front of the thread | 13 mm |
| Length of thread | 9 mm |
| Preset ring diameter | 18 mm |

### Targets

Commercial actuators give useful targets:

- [Siemens SSA911](https://sid.siemens.com/r/A6V14128236/27143496459___en-US_30568181515)
  fits M30x1.5 valves needing 90 N, shut at 9.0 mm or more and fully open at
  14.5 mm or less.
- [Resideo Thera-6](https://homecomfort.resideo.com/sites/Europe/en-GB/Solutions/energy_saving_solutions/Pages/thera-6.aspx)
  lists a 90 N closing force and an 11.5 mm closing dimension.

Those figures came from search excerpts, so check them against the datasheets.
Design targets: **120 N** of push and **at least 7 mm** of travel, enough to
cover the 9.0-14.5 mm range with room to fit the head unloaded.

- **Valve connection:** an M30x1.5 collar. The valve photographed looks like a
  Danfoss RA type: no thread of its own, but a plastic adapter clamped to its
  neck provides one. The adapter stays on and the new head screws onto it.
- **Orientation:** the valve is horizontal, so the head sticks out sideways and
  its weight hangs from the adapter. It should be light and short.
- **Valve pin:** about 2 mm across, judging by the photo. The plunger needs a
  flat metal face, since plastic would dent, and a close guide so that it never
  pushes the pin sideways.
- **Motor:** 6 V N20 geared DC motor with a magnetic encoder, about 298:1. Look
  for at least 3 kg.cm stall torque: listings for the "same" motor range from
  about 1 to 10. That gives a 2.3x margin straight from the cell, with no boost
  converter.
- **Force limit:** that motor could push with roughly 280-450 N if it stalled,
  enough to damage a valve or the head, or push the head off its plastic
  adapter. The driver must limit current in
  hardware, not only in firmware.
- **Screw:** M5x0.8 or finer. It self-locks, so the valve holds position with
  the motor off. A Tr8x8 printer lead screw would be pushed back by the pin.
- **Load path:** printed plastic, with metal only at the wear points: the M5 thread,
  the pin contact and the motor shaft. Custom metal would cost too much per
  head. Plastic creeps under constant load near heat, so expect some calibration
  drift and recalibrate now and then.
- **Printed parts:** PETG, which is easy to print at home. It softens at about
  75-80 C, so measure the adapter with the heating at full flow temperature.
  Above about 60 C, print at least the nose and collar in ASA. PLA softens at
  55-60 C, so use it only to test fits.

### First model

The [3D model](https://claude.ai/artifact/RALkuW9bdRywymauzZ2E11) is private to
its owner. Nothing has been made from it yet.

| Outside | Cut through the middle |
|---|---|
| ![The head on its sideways valve, from two sides](images/head-model.png) | ![Section showing the motor, screw, printed nose and pin](images/head-section.png) |

- **Size:** 46 mm across, ending about 95 mm beyond the front of the adapter.
  The motor sits in line with the screw, which sets the length.
- **How it works:** the motor turns a printed cup, which turns an M5 screw in a
  brass insert fixed in the printed nose. The screw pushes the pin through a
  steel ball and a flat steel face. The pusher travels 7 mm.
- **Cable:** the RJ45 socket faces the floor, so the lead drops straight down.
- **Printed parts:** six, about 100 g of PETG, with no supports: shell, frame,
  nose, collar, drive cup and pusher.
- **Bought metal parts:** M5 and M2.5 heat-set inserts, a 3 mm model wheel
  collar, a 4 mm steel ball, and ordinary screws and nuts.

Strength estimates are for a typical print. Half of PETG's strength and 30% of
ASA's is taken off for heat; both figures are assumptions. The target safety
factor is 2.

| Part | Load | PETG | ASA |
|---|---|---|---|
| Nose | Held shut, 120 N for 1000 hours | 2.8 | 2.9 |
| Collar | Held shut, 120 N for 1000 hours | 3.6 | 3.8 |
| Nose | Motor stall, 450 N | **1.7, too weak** | 2.0 |
| Collar | Motor stall, 450 N | 2.1 | 2.6 |
| Drive cup | Motor stall, 0.3 N.m | **1.7, too weak** | 2.1 |

**Limit the motor to 0.2 N.m in hardware**, about two thirds of stall. That
should bring every PETG part to about 2.5. The design push of 120 N needs about
0.08 N.m. A poor print could still break in a full stall, and the limit may need
to be lower still to protect the grey adapter.

Not tested: the grey plastic adapter, printed thread fit, motor torque, wear,
and real temperatures at the valve.

Still missing before a head can be built:

- The small circuit board behind the RJ45 socket is only an outline. It has no
  tracks or holes yet.
- There is under 1 mm behind the motor, so its wires must leave from the side.
- The valve, motor and socket sizes need measuring.

The pipe temperature sensor should clip to the copper pipe. The plastic adapter
would insulate one inside the head.

## Wall box

The [3D model](https://claude.ai/artifact/DZ1JzVL4qfaxabC4Fq4RTd) is private to
its owner. Nothing has been made from it yet.

| Outside | Front and screen removed |
|---|---|
| ![Square white box with a round screen low on the front](images/wall-box-model.png) | ![Back tray with two cells, two fuses, circuit board, cable socket and sensor corner](images/wall-box-inside.png) |

- **Size:** 98 mm wide, 102 mm high and 32 mm deep.
- **Charging:** no radiator has a socket nearby, so the box lifts off a hidden
  wall plate and is charged elsewhere. The valve stays where it is meanwhile.
- **Room sensor:** in its own vented corner at the bottom, walled off from the
  warm electronics.
- **Printed parts:** five, about 117 g of PETG.
- **Reversed cells:** a recess round each plus contact is meant to keep a
  reversed cell from connecting. It only works if the cell's button stands out
  more than about 1.2 mm.
- **Screen board size:** a guess, 40 mm across and 6 mm deep. Only the ring and
  its clamp depend on it.
- **Strength:** for a 100 N tug on the cable, the wall plate is estimated at a
  safety factor of 2.1 and the back at 2.8, against a target of 2. A poor print
  could break sooner. Drops, heat and wear on the catches were not tested.

**Don't fit cells yet.** A safety review found these faults, all still open:

| Fault | Proposed change |
|---|---|
| The battery circuit is not drawn, and a bare RJ45 socket does not fit stripboard | One checked wiring diagram for named modules, and a breakout board for the socket |
| The two 2 A fuses could let about 4 A flow without tripping, through a small plug that is often rated 1 A | About 1.1 A at each cell, plus a 1 A fuse in the screen board's lead, once currents are measured |
| Charging current is unconfirmed and nothing cuts off a hot cell | Measure it, and add a cut-off at about 60 C against the cells |
| Battery leads pass close to the shell's screw posts and could be crushed | Shorten the cell shelf by 4 mm at each end |
| Plain PETG keeps burning once lit | Flame-retardant (V-0) PETG for the shell, back and clamp |
| A tripped fuse can get hotter than PETG can stand | Hold it clear of the plastic |

The review can miss things. Someone qualified should check the wiring and
charging before any cells go in.

## Calibration

The motor drives the pin in slowly while logging current against position:

1. **Free travel:** low, flat current.
2. **Contact with the pin:** current steps up. This is 100% open.
3. **Spring compression:** current climbs steadily.
4. **Seat:** current climbs sharply. This is 0%.

Both ends are stored in flash. The head then backs off so that it never rests
against a hard stop. Comparing each new trace with the stored one also reveals
a sticking pin, a worn seat or a head that has worked loose.

Most radiator valves deliver most of their flow in the first part of the
stroke, so 50% travel is not 50% heat. The mechanical position is always
reported. A corrected scale can be added once pipe temperatures are logged.

## Control and Home Assistant

- The control loop runs **in the wall box**, using its own temperature sensor.
  Home Assistant supplies the setpoint, so rooms still heat if it is down.
- **Modes:** automatic (hold a temperature) and manual (hold a position).
- **Entities:** climate, valve position, battery, room temperature and
  humidity, pipe temperature, last calibration, fault text, calibrate button.
- **Existing demand logic:** the position sensor can take the `trv_position`
  label, so the current boiler automation should work without changes.
- **Failsafe:** on a nearly flat battery, the valve moves to a frost-safe
  opening while it still has the energy. That opening must not count as heat
  demand. At or above the 15% demand threshold it would run the boiler
  indefinitely, so demand needs its own signal or the opening must be lower.

## Power

No radiator has a convenient socket, so the battery is the main supply and
USB-C is only for charging. The wall box has room for bigger cells than a TRV
head does, which is the main way this design makes batteries less annoying.

Estimated days per charge, from `tools/sizing.py`. This includes the motor and
ten short looks at the screen each day. The currents are assumptions until bench
test 1 replaces them.

| Radio | 1 x 18650 | 1 x 21700 | 2 x 21700 |
|---|---|---|---|
| Thread, sleepy (250 to 60 uA) | 200-310 | 300-450 | **490-660** |
| Wi-Fi, waking every 15 min | 140 | 220 | 380 |
| Wi-Fi, always on | 4 | 6 | 12 |

- Two parallel cells must be the same model and at the same voltage when first
  joined, and the pack needs a protection circuit.
- The encoder and pipe sensor are switched off between moves.
- Where a cable can be hidden, the wall box can sit nearer a socket and stay
  plugged in. Use thicker 26 AWG cable for runs over about 3 m, because the
  motor current drops too much voltage in thin flat leads.

## Radio

**Thread**, using ESPHome. The device sleeps and checks for messages every two
seconds, so a command should act within about that time.

| | Wi-Fi | Zigbee | Thread |
|---|---|---|---|
| Quick to respond on battery | No | Yes | Yes |
| ESPHome entities | All | Sensors, numbers, switches and lights only | All |
| Extra hardware | None | None, the network exists | Border router |

Zigbee's limit is decisive: ESPHome 2026.12.2 cannot present a thermostat or
valve over it. Over Thread, the same ESPHome features work as over Wi-Fi.

Things to know about Thread:

- **Border router:** none was found in Home Assistant. A Home Assistant Connect
  ZBT-2 (about 38 GBP) dedicated to Thread is the recommended choice. ESPHome
  can turn an ESP32-C6 into one, but that feature is new and heating should not
  depend on it yet.
- **Coverage:** battery devices do not relay for each other. Rooms far from the
  border router need a mains-powered Thread device in between. A spare ESP32-C6
  on a USB charger does this.
- **Updates:** over-the-air updates need polling turned off first. The firmware
  has a "Maintenance mode" switch for this.

## Wall box screen

A round touch screen shows room and target temperature as a dial, with valve
position and battery. The backlight stays off until the screen is touched.

| Waveshare board | Shape | Notes |
|---|---|---|
| ESP32-C6-Touch-LCD-1.28 | Round, 240x240 | **Preferred.** ESPHome supports its touch chip (CST816S), and it has a battery connector and charger |
| ESP32-C6-Touch-AMOLED-1.43 | Round, 466x466 | Sharper, but more pixels for the C6 to draw |
| ESP32-C6-Touch-LCD-1.47 | Rectangular | Already used here, but its touch chip needs a third-party component |

Check before committing to the 1.28 board: its sleep current is not published,
and extra chips on it may draw too much. It has about six spare pins, which is
just enough. The final PCB could instead carry the bare 1.28 inch display
module, which avoids both problems.

## Extra features

In order of value for effort:

1. **Proof of heat.** The pipe sensor shows whether hot water arrived after the
   valve opened. That separates "valve open" from "radiator heating" and
   catches stuck pins, airlocks and a boiler that did not fire.
2. **Seized-pin prevention.** A full stroke every week or two through summer.
3. **Quiet hours.** Fewer, slower movements at night in bedrooms.
4. **Open-window detection** from a rapid fall in room temperature.
5. **Proportional demand.** Report how much heat each room wants, so the boiler
   logic can ignore one valve that is barely open.
6. **Balancing assistant.** Compare warm-up times across radiators and suggest
   lockshield adjustments.
7. **Self-charging from the radiator.** A thermoelectric generator on the pipe
   tops up the cell. With no sockets nearby, this is the only route to never
   charging at all. [ZHAW](https://www.zhaw.ch/en/engineering/institutes-centres/ines/energy-self-sufficient-systems/smart-radiator)
   has demonstrated a self-powered valve, and Micropelt sold one. This is an
   experiment for after the basic version works; the board should have a spare
   charging input for it.

## Prior art

- [floor-heating-proportional-valve](https://www.github.com/nliaudat/floor-heating-proportional-valve):
  printed actuator with an N20 motor, ESP32-C3 and ESPHome. The closest match.
  Its licence is CC BY-NC-SA, so do not copy parts of it in without deciding
  whether that licence suits this repository.
- [VdMot_Controller](https://github.com/Lenti84/VdMot_Controller): drives
  HmIP-VDMOT heads, counting motor turns from back-EMF. Those heads are a
  ready-made fallback if the printed one disappoints.
