# Log

## 2026-12-24: Session 1

- Reviewed the current heating setup: eight battery TRVs, room sensors, and
  boiler demand driven by valve position. Repeated silent failures from flat
  batteries are the main problem to solve.
- Reviewed the ESPHome blind controllers. The calibration and saved-position
  approach carries over; the motor and driver do not.
- Wrote the design, decisions, bench tests and sizing script.
- Several reference sites were blocked from the session, so figures marked as
  search excerpts still need checking at source.

Later in the same session:

- No radiator has a convenient socket, so the design is now battery first.
- Chose Thread over Zigbee and Wi-Fi, and added a round touch screen.
- Wrote `firmware/radio-test.yaml`. It passes ESPHome 2026.12.2 validation but
  has **not been compiled**: the session could not reach Espressif's download
  server. It has not run on hardware either.

- The valves look like Danfoss RA, all with the same clamp-on M30 adapter.
- Made the first 3D model of the valve head and checked its fit, motion and
  metal strength. Its valve sizes come from photos.

- Redesigned the head without custom metal parts, so it can be made at home. The
  printed parts are now PETG. They pass the strength estimates in normal use, but
  the nose and drive cup need a motor limit of 0.2 N.m to meet the target in a stall.

- Made the first 3D model of the wall box. A safety review found six battery
  faults, and the design was changed to deal with them.
- Waveshare's drawings and schematic settled the screen board's outline, charging
  current and free pins.
- Drew the wiring. Nothing has been built or powered.

- Switched to one 21700 cell and redrew the box round it and the new circuit
  board. It is 20 mm shorter.
- Designed the [wall box board](../hardware/wall-box/README.md) for JLCPCB to
  assemble. It passes KiCad's checks but has not been made or tested.
- A second safety check found a build step that had you solder beside a fitted
  cell. The step now has you take the cell out first. The cut-off is now
  45 C, not 60 C, so that it should stop charging a hot cell sooner.
- [Priced the parts](costs.md) for one radiator and for eight.
  At about 102-110 GBP each it costs too much: a Sonoff TRVZB is 22-25 and an
  Aqara W600 42-50. One board without the touch screen might bring it to 65-70.
- Looked again at a NEMA 17 stepper with a TMC2209, and kept the N20 motor.

- Dropped the touch screen. The radio, charger, room sensor and motor driver are now on
  [one board](../hardware/wall-box/README.md), and the box is 13.5 mm shorter with two
  buttons. The board passes KiCad's checks but has not been made or tested.
- [Priced it again](costs.md): about 80-89 GBP a radiator, not the 65-70 hoped for.

- Changed the wall box again, to [a simple board](../hardware/wall-box/README.md) that three
  bought modules plug into, one 2000 mAh LiPo pouch, and ordinary PETG. The board can be
  ordered bare or etched at home with 12 wire links. It passes KiCad's checks but has not
  been made or tested. The box is 13.5 mm taller and 2.4 mm deeper.
- The FireBeetle's charger turned out to have no temperature input in use and no time limit,
  so the 45 C cut-off and the pouch's own circuit matter more.

**Next:** have the circuit checked. Print the head's collar and try it on an adapter, measure two
valves, and open the dead Tuya head.
