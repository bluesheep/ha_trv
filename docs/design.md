# Design

## Requirements

| # | Requirement | How it is met |
|---|---|---|
| R1 | Report battery level | Battery voltage measured by the screen board, giving an approximate percentage |
| R2 | Report valve position, 0-100% | Motor shaft encoder, scaled between the calibrated ends |
| R3 | Set valve position, 0-100% | Home Assistant `valve` entity with position, plus a `number` |
| R4 | Calibrate both ends | Automatic, from motor current; manual override available |
| R5 | Connect to Home Assistant | ESPHome |
| R6 | Stop batteries being a chore | A large rechargeable cell in the wall box, which lifts off to charge over USB-C about once a year |
| R7 | Hand-solderable or made by JLCPCB | Small parts fitted by JLCPCB; the rest plugs in |
| R8 | Respond quickly | Commands act within a few seconds, on battery |
| R9 | Local control | Round touch screen on the wall box |

Position is defined as **0% = valve shut, 100% = fully open**.

## Architecture

```
 radiator valve                                wall box, away from the heat
+------------------+   flat white Cat6 lead   +--------------------------------+
| motor + encoder  |==========================| ESP32-C6     motor driver      |
| lead screw       |   (8 wires, RJ45)        | 1 x 21700    USB-C charging    |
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
| ![Wide white box with a round screen low on the front](images/wall-box-model.png) | ![Back tray with one cell, its fuse and heat cut-off, circuit board, cable socket and sensor corner](images/wall-box-inside.png) |

- **Size:** 108 mm wide, 87 mm high and about 28 mm deep.
- **Cell:** one protected 21700 with a raised button, about 75 mm long.
- **Charging:** no radiator has a socket nearby, so the box lifts off a hidden
  wall plate and is charged elsewhere. The valve stays where it is meanwhile.
  The screen board charges at 0.5 A, so a full charge takes about 10 to 12
  hours. Stay nearby: use a few daytime sessions, or a separate charger.
- **Room sensor:** in its own vented corner at the bottom, walled off from the
  warm electronics. It takes Adafruit's 25.5 x 17.7 mm board.
- **Circuit board:** [our own, 60 x 47.5 mm](../hardware/wall-box/README.md),
  held by four screws.
- **Printed parts:** five. The shell, back, ring and clamp are flame-retardant
  (V-0) PETG. The wall plate is plain PETG.
- **Reversed cell:** a recess round the plus contact is meant to keep a reversed
  cell from connecting. It only works if the button stands out more than about
  1.2 mm. The circuit board has a second guard, which does not help while USB is
  plugged in.
- **Cable clip:** the plug's clip faces the wall. A notch in the box's bottom edge
  should let a fingertip reach it. Try this on a print.
- **Strength:** for a 100 N tug on the cable, the estimated safety factors are 2.0
  for the wall plate, 2.1 for the back and 2.4 for the ledge under the circuit
  board, against a target of 2. A poor print could break at about 70 N. Drops,
  heat and wear on the catches were not tested.

### Battery protection

A safety review of the first version found six faults. These changes are meant to
deal with them. None has been built or tested.

| Fault | Now |
|---|---|
| Circuit not drawn | Drawn as a [schematic](../hardware/wall-box/wall-box-schematic.pdf) and a circuit board |
| Fuses too large | One-time 1 A fuse at the cell and another in the screen board's supply |
| Nothing cut off a hot cell | 45 C cut-off pressed against the cell, in line for charging and use |
| Leads could be crushed | More room, and fences round the nearest screw posts |
| Plain PETG burns | V-0 PETG for the case |
| Tripped resettable fuse stays hot | One-time fuses, which do not |

The cut-off only senses heat where it touches the cell, and V-0 plastic will not
contain a burning cell. **Someone who knows lithium cells should check the wiring
before one goes in.**

A second check, on the one-cell version, left these open:

- **Tripped cut-off:** the cut-off was changed from 60 C to 45 C, because most
  lithium cells should not be charged above about 45 C. One KSD9700 datasheet
  lists it as opening at 45 C and closing at 25 C, each give or take 5 C. So once
  tripped, the box may stay off until it is cooled to about 20 C. The valve stays
  where it was.
- **Motor run time:** no hardware limits it, so the firmware must stop the motor
  after a set time.
- **Network sockets:** the lead fits real network equipment. The labels are the
  only guard.
- **Long charges:** use a separate bay charger where possible.

### Wiring

The Waveshare ESP32-C6-Touch-LCD-1.28 schematic gives its 12-way SH1.0 socket these
signals:

| Pin | Signal | Goes to |
|---|---|---|
| 1, 2 | GND, 3V3 | Ground; supply for the room sensor and current chip |
| 3, 4 | RESET, BOOT | Nothing |
| 5, 6 | IO1, IO2 | Motor driver AIN1, AIN2 |
| 7 | IO3 | Encoder A (cable 3), through 1 kohm |
| 8 | IO6 | Pipe sensor (cable 7), with 4.7 kohm to cable 5 |
| 9 | RXD (IO17) | Encoder B (cable 4), through 1 kohm |
| 10 | TXD (IO16) | Driver SLP, and the switch for the head's 3.3 V (cable 5) |
| 11, 12 | I2C SCL, SDA | Room sensor and INA219 current chip |

- The motor runs from the fused cell through 0.1 ohm, never from the 3.3 V supply.
- TXD goes high to wake the motor driver and to switch on 3.3 V for the head, which
  has its own 0.1 A resettable fuse.
- The motion chip's INT2 shares IO6, so firmware must leave it off. Log over USB,
  because TXD is in use.
- The battery plug is GH1.25 on the schematic but MX1.25 in shop listings. Try one
  against the socket before buying several.
- Both leads to the screen board must join pin 1 to pin 1.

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
USB-C is only for charging. The wall box has room for a bigger cell than a TRV
head does, which is the main way this design makes batteries less annoying.

Estimated days per charge, from `tools/sizing.py`. This includes the motor and
ten short looks at the screen each day. The currents are assumptions until bench
test 1 replaces them.

| Radio | 1 x 18650 | 1 x 21700 (chosen) | 2 x 21700 |
|---|---|---|---|
| Thread, sleepy (250 to 60 uA) | 200-310 | **300-450** | 490-660 |
| Wi-Fi, waking every 15 min | 140 | 220 | 380 |
| Wi-Fi, always on | 4 | 6 | 12 |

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
and extra chips on it may draw too much. Its battery-sensing resistors alone take
about 14 uA. A later PCB could instead carry the bare 1.28 inch display module.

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
