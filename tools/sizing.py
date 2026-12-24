#!/usr/bin/env python3
"""First-pass sizing for the valve actuator and its battery.

Every input marked ASSUMED needs replacing with a measurement (see
docs/bench-tests.md). Standard library only: python3 tools/sizing.py
"""
from math import cos, pi, radians

# --- Valve -----------------------------------------------------------------
DESIGN_FORCE_N = 120.0   # commercial M30x1.5 actuators quote 90 N; margin on top
MEAN_FORCE_N = 60.0      # ASSUMED average over the stroke
STROKE_MM = 4.0          # ASSUMED useful pin travel

# --- Lead screws: (name, lead mm, pitch diameter mm, thread half-angle deg) --
SCREWS = [
    ("M4x0.7", 0.7, 3.545, 30.0),
    ("M5x0.8", 0.8, 4.480, 30.0),
    ("Tr8x2 (single start)", 2.0, 7.0, 15.0),
    ("Tr8x8 (four start)", 8.0, 7.0, 15.0),
]
FRICTION = 0.20          # ASSUMED steel on brass, barely greased

# --- Motor candidates: (name, usable torque at the output shaft, N.m) --------
MOTORS = [
    ("28BYJ-48 direct", 0.029),                  # 300 gf.cm pull-in, datasheet
    ("28BYJ-48 + 5:1 printed gear", 0.029 * 5 * 0.8),
]

# --- Energy ------------------------------------------------------------------
GEARMOTOR_EFF = 0.25     # ASSUMED small brushed gearmotor, electrical to shaft
STROKES_PER_DAY = 6.0    # ASSUMED full-stroke equivalents
CELL_MAH, CELL_V, USABLE = 3000.0, 3.7, 0.85
SELF_DISCHARGE_MAH_DAY = 3000 * 0.02 / 30

WIFI_WAKE_S, WIFI_WAKE_MA = 4.0, 100.0   # ASSUMED boot + join + API + sleep
SLEEP_UA = 20.0                          # ASSUMED whole board, deep sleep
THREAD_AVG_UA = (60.0, 250.0)            # ASSUMED range, sleepy end device
WIFI_ALWAYS_ON_MA = 30.0                 # ASSUMED, modem power save


def screw_torque(force, lead, d2, half_angle):
    """Torque (N.m) to drive the screw against `force`, and if it self-locks."""
    mu = FRICTION / cos(radians(half_angle))
    torque = force * d2 / 2e3 * (lead + pi * mu * d2) / (pi * d2 - mu * lead)
    return torque, pi * mu * d2 > lead


def life_days(radio_mah_day, motor_mah_day):
    return CELL_MAH * USABLE / (radio_mah_day + motor_mah_day + SELF_DISCHARGE_MAH_DAY)


def main():
    print(f"Screw torque at {DESIGN_FORCE_N:.0f} N (thrust bearing friction ignored)")
    for name, lead, d2, angle in SCREWS:
        torque, locks = screw_torque(DESIGN_FORCE_N, lead, d2, angle)
        eff = DESIGN_FORCE_N * lead / 1e3 / (2 * pi * torque)
        print(f"  {name:22} {torque*1e3:6.0f} mN.m  eff {eff:4.0%}  "
              f"{'self-locking' if locks else 'BACK-DRIVES'}")

    torque, _ = screw_torque(DESIGN_FORCE_N, *SCREWS[1][1:])
    print(f"\nMotor margin on {SCREWS[1][0]}")
    for name, available in MOTORS:
        print(f"  {name:30} {available*1e3:5.0f} mN.m  margin x{available/torque:.1f}")
    print(f"  {'geared DC motor, needed for x2':30} {2*torque*1e3:5.0f} mN.m")

    eff = SCREWS[1][1] / 1e3 * MEAN_FORCE_N / (
        2 * pi * screw_torque(MEAN_FORCE_N, *SCREWS[1][1:])[0])
    stroke_j = MEAN_FORCE_N * STROKE_MM / 1e3 / (eff * GEARMOTOR_EFF)
    motor_mah = stroke_j * STROKES_PER_DAY / CELL_V / 3.6
    print(f"\nEnergy per full stroke ~{stroke_j:.1f} J; "
          f"{STROKES_PER_DAY:.0f} strokes/day = {motor_mah:.1f} mAh/day")

    print(f"\nLife of one {CELL_MAH:.0f} mAh 18650")
    sleep = SLEEP_UA * 24 / 1e3
    for minutes in (5, 15):
        radio = 1440 / minutes * WIFI_WAKE_S * WIFI_WAKE_MA / 3600 + sleep
        print(f"  Wi-Fi, wake every {minutes:2} min     {life_days(radio, motor_mah):5.0f} days")
    for ua in THREAD_AVG_UA:
        print(f"  Thread sleepy, {ua:3.0f} uA avg   {life_days(ua*24/1e3, motor_mah):5.0f} days")
    hours = life_days(WIFI_ALWAYS_ON_MA * 24, motor_mah) * 24
    print(f"  Wi-Fi always on (USB lost)  {hours:5.0f} hours")


if __name__ == "__main__":
    main()
