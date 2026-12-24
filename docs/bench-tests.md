# Bench tests

Parts are in [shopping-list.md](shopping-list.md). Tests 1 and 2 are
independent, so do them in either order.

## 1. Thread radio

This is the biggest unknown, so prove it before spending on the rest. Flash
[radio-test.yaml](../firmware/radio-test.yaml), run it from the pouch for a week,
and place it where the furthest wall box would go.

| Check | Pass |
|---|---|
| Time from setting the position to seeing it echoed | 3 s or less, nearly always |
| Average current, or battery drop over the week | 250 uA or less |
| Goes unavailable in Home Assistant | Never, over the week |
| Over-the-air update using Maintenance mode | Works |

A 250 uA draw takes about 42 mAh a week, too little to read from battery
voltage on a full battery. Use a current meter that handles microamps.

## 2. Survey and measure the valves

**Take off only the TRV head. Never unscrew the valve body or the pin's gland
nut: the system is under pressure and the water may be hot.** Without a head,
the valve springs fully open.

| Radiator | Valve make/model | Adapter fitted? | Head to wall box cable run (m) |
|---|---|---|---|
| | | | |

Then measure the pin with calipers on at least two valves, or on all of them if
the makes differ.

| Valve | Pin height, released (mm) | Pin height, shut (mm) | Travel (mm) | Force to shut (N) |
|---|---|---|---|---|
| | | | | |

Leave the clamp-on adapter in place and measure from the front edge of its
thread. Also note the pin's diameter. For force, press the pin
with a flat rod through a luggage or kitchen scale: 1 kg is 9.8 N, so expect
roughly 5-10 kg. Pass: 90 N or less, and 5.5 mm of travel or less.

## 3. Open up a spare or failed TRV

Photograph the gear train, motor, screw and M30 nut. Note the motor voltage. It
is a working example of this mechanism, and may supply parts for the first rig.

## 4. First powered rig

| Check | Pass |
|---|---|
| Push against a scale | 120 N without stalling |
| Current trace against position | Pin contact and seat both visible |
| Repeatability over 20 calibrations | Seat position within 0.1 mm |
| Holding when unpowered | No movement overnight against the pin |
| Noise at 1 m | Acceptable in a bedroom at night |
| Energy per full stroke | Compare with the 4.9 J estimate |

## 5. On a hot radiator

Fit the rig to one radiator for a week. Log head temperature, seat drift and
missed moves. This decides the filament and whether the load path is stiff
enough. PCB work starts after it passes.
