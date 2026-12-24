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
CELL_V, USABLE = 3.7, 0.85
SELF_DISCHARGE_PER_MONTH = 0.02          # ASSUMED
PACKS = [("1 x 18650", 3000.0), ("1 x 21700", 5000.0), ("2 x 21700", 10000.0)]

WIFI_WAKE_S, WIFI_WAKE_MA = 4.0, 100.0   # ASSUMED boot + join + API + sleep
SLEEP_UA = 20.0                          # ASSUMED whole board, deep sleep
THREAD_AVG_UA = (60.0, 250.0)            # ASSUMED range, sleepy end device
WIFI_ALWAYS_ON_MA = 30.0                 # ASSUMED, modem power save
SCREEN_MA, SCREEN_S_PER_DAY = 60.0, 150.0  # ASSUMED ten 15-second looks a day

# --- What a stalled motor could do -------------------------------------------
STALL_KGCM_AT_6V = 3.0                   # minimum to look for when buying


def screw_torque(force, lead, d2, half_angle):
    """Torque (N.m) to drive the screw against `force`, and if it self-locks."""
    mu = FRICTION / cos(radians(half_angle))
    torque = force * d2 / 2e3 * (lead + pi * mu * d2) / (pi * d2 - mu * lead)
    return torque, pi * mu * d2 > lead


def life_days(pack_mah, load_mah_day):
    return pack_mah * USABLE / (load_mah_day + pack_mah * SELF_DISCHARGE_PER_MONTH / 30)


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

    screen_mah = SCREEN_MA * SCREEN_S_PER_DAY / 3600
    print(f"Touch screen, off unless touched: {screen_mah:.1f} mAh/day")

    sleep = SLEEP_UA * 24 / 1e3
    base = motor_mah + screen_mah
    loads = [(f"Thread sleepy, {ua:.0f} uA", ua * 24 / 1e3 + base) for ua in THREAD_AVG_UA]
    loads += [(f"Wi-Fi, wake every {m} min",
               1440 / m * WIFI_WAKE_S * WIFI_WAKE_MA / 3600 + sleep + base)
              for m in (15, 5)]
    loads.append(("Wi-Fi always on", WIFI_ALWAYS_ON_MA * 24 + base))
    print("\nBattery life in days, motor and screen included")
    print(f"  {'':26}" + "".join(f"{name:>12}" for name, _ in PACKS))
    for name, load in loads:
        print(f"  {name:26}" + "".join(f"{life_days(mah, load):12.0f}" for _, mah in PACKS))

    print(f"\nPush at motor stall ({STALL_KGCM_AT_6V:.0f} kg.cm at 6 V motor)")
    for volts in (6.0, 3.7):
        stall = STALL_KGCM_AT_6V * 0.0981 * volts / 6.0
        print(f"  {volts} V: {stall*1e3:4.0f} mN.m, x{stall/torque:.1f} of design torque, "
              f"{DESIGN_FORCE_N*stall/torque:4.0f} N")


if __name__ == "__main__":
    main()
