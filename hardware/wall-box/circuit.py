"""The wall box circuit: every part and what each of its pins connects to.

The schematic and the board are both generated from this file.
LCSC numbers left empty have not been confirmed.
"""

R0603 = "Resistor_SMD:R_0603_1608Metric"
R1206 = "Resistor_SMD:R_1206_3216Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
SOT23 = "Package_TO_SOT_SMD:SOT-23"
NC = None

# block -> title and note printed on the schematic
# JLCPCB / LCSC part numbers, checked for stock and pinout on 24 December 2026
LCSC = {
    "J1": "C131337", "J2": "C189893", "J3": "C160411", "J4": "C86577", "J5": "C160404",
    "Q1": "C15127", "Q2": "C15127", "Q3": "C8545", "U1": "C50506", "U2": "C87469", "U3": "C2836319",
    "F1": "C151135", "F2": "C70065",
    "R1": "C25803", "R2": "C25803", "R7": "C25803", "R8": "C25804", "R9": "C25804", "R10": "C23162",
    "R11": "C21190", "R12": "C21190", "R13": "C22775",
    "R3": "C17928", "R4": "C17928", "R5": "C17928", "R6": "C25334",
    "C1": "C15850", "C2": "C15850", "C3": "C15850", "C4": "C14663", "C7": "C14663",
    "C5": "C23630", "C6": "C57112", "C8": "C15849",
}

BLOCKS = {
    "power": ("Battery input", "The cell's own fuse and the 45 C cut-off are in the lead to J1.\n"
              "Q1 blocks a reversed cell while USB is unplugged."),
    "screen": ("Screen board", "J3 matches the 12-way socket on the Waveshare ESP32-C6-Touch-LCD-1.28.\n"
               "Both plugs must be wired pin 1 to pin 1."),
    "motor": ("Motor driver", "Current limit = 0.2 V / resistance at AISEN.\n"
              "R3 alone: 0.2 A. Bridge JP1: 0.4 A. Bridge JP1 and JP2: 0.6 A."),
    "sense": ("Motor current", "INA219 at address 0x40."),
    "head": ("Valve head", "Not Ethernet. HEAD_3V3 is on only while EN is high.\n"
             "U3 clamps static picked up by the cable."),
    "sensor": ("Room sensor", "Qwiic / STEMMA QT pin order."),
}


def part(ref, value, symbol, footprint, block, pins, desc, fit=True):
    return dict(ref=ref, value=value, symbol=symbol, footprint=footprint,
                block=block, pins=pins, desc=desc, lcsc=LCSC.get(ref, ""), fit=fit)


def res(ref, value, a, b, block, desc="0603 1%", fp=R0603):
    return part(ref, value, "Device:R", fp, block, {"1": a, "2": b}, desc)


def cap(ref, value, a, block, desc, fp=C0603, b="GND"):
    return part(ref, value, "Device:C", fp, block, {"1": a, "2": b}, desc)


PARTS = [
    # Battery input
    part("J1", "CELL", "Connector_Generic:Conn_01x02",
         "Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical", "power",
         {"1": "CELL_IN", "2": "GND"}, "JST PH 2-pin, upright, through-hole"),
    part("Q1", "AO3401A", "Transistor_FET:AO3401A", SOT23, "power",
         {"1": "Q1_G", "2": "VBAT", "3": "CELL_IN"}, "P-channel MOSFET, SOT-23"),
    res("R1", "100k", "Q1_G", "GND", "power"),
    cap("C1", "10uF", "VBAT", "power", "0805 10 V X5R or better", C0805),
    part("F1", "1A", "Device:Fuse", "Fuse:Fuse_1206_3216Metric", "power",
         {"1": "VBAT", "2": "SCREEN_BAT"}, "1206 fuse, 1 A, one-time"),
    # Screen board
    part("J2", "SCREEN BAT", "Connector_Generic:Conn_01x02",
         "Connector_JST:JST_GH_SM02B-GHS-TB_1x02-1MP_P1.25mm_Horizontal", "screen",
         {"1": "GND", "2": "SCREEN_BAT"}, "JST GH 2-pin, side entry"),
    part("J3", "SCREEN IO", "Connector_Generic:Conn_01x12",
         "Connector_JST:JST_SH_SM12B-SRSS-TB_1x12-1MP_P1.00mm_Horizontal", "screen",
         {"1": "GND", "2": "3V3", "3": NC, "4": NC, "5": "MOT_IN1", "6": "MOT_IN2",
          "7": "ENC_A", "8": "PIPE", "9": "ENC_B", "10": "EN", "11": "SCL", "12": "SDA"},
         "JST SH 12-pin, side entry"),
    cap("C2", "10uF", "3V3", "screen", "0805 10 V X5R or better", C0805),
    res("R2", "100k", "EN", "GND", "screen"),
    # Motor driver
    part("U1", "DRV8833PWP", "Driver_Motor:DRV8833PWP",
         "Package_SO:HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.46x2.31mm_ThermalVias", "motor",
         {"1": "EN", "2": "MOTOR_A", "3": "AISEN", "4": "MOTOR_B", "5": NC, "6": "GND", "7": NC,
          "8": NC, "9": "GND", "10": "GND", "11": "VCP", "12": "VM", "13": "GND", "14": "VINT",
          "15": "MOT_IN2", "16": "MOT_IN1", "17": "GND"}, "Dual H-bridge, HTSSOP-16"),
    cap("C3", "10uF", "VM", "motor", "0805 10 V X5R or better", C0805),
    cap("C4", "100nF", "VM", "motor", "0603 X7R"),
    cap("C5", "2.2uF", "VINT", "motor", "0603 10 V X5R or better"),
    cap("C6", "10nF", "VCP", "motor", "0603 X7R", b="VM"),
    res("R3", "1R", "AISEN", "GND", "motor", "1206 1%, 0.25 W or more", R1206),
    res("R4", "1R", "LIM1", "GND", "motor", "1206 1%, 0.25 W or more", R1206),
    res("R5", "1R", "LIM2", "GND", "motor", "1206 1%, 0.25 W or more", R1206),
    part("JP1", "0.4A", "Jumper:SolderJumper_2_Open",
         "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", "motor",
         {"1": "AISEN", "2": "LIM1"}, "Solder bridge", fit=False),
    part("JP2", "0.6A", "Jumper:SolderJumper_2_Open",
         "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", "motor",
         {"1": "AISEN", "2": "LIM2"}, "Solder bridge", fit=False),
    # Motor current
    res("R6", "0R1", "VBAT", "VM", "sense", "1206 1%, 0.25 W or more", R1206),
    part("U2", "INA219AIDCNR", "Sensor_Energy:INA219AxDCN", "Package_TO_SOT_SMD:SOT-23-8", "sense",
         {"1": "VBAT", "2": "VM", "3": "GND", "4": "3V3", "5": "SCL", "6": "SDA",
          "7": "GND", "8": "GND"}, "Current sensor, SOT-23-8"),
    cap("C7", "100nF", "3V3", "sense", "0603 X7R"),
    # Valve head
    part("J4", "VALVE HEAD", "Connector:RJ45",
         "wall-box:RJ45_Connfly_DS1128-05_Horizontal", "head",
         {"1": "MOTOR_A", "2": "MOTOR_B", "3": "ENC_A_CABLE", "4": "ENC_B_CABLE",
          "5": "HEAD_3V3", "6": "GND", "7": "PIPE_CABLE", "8": "GND"},
         "RJ45 jack, unshielded, through-hole, Connfly DS1128-05-S8B8P"),
    part("Q2", "AO3401A", "Transistor_FET:AO3401A", SOT23, "head",
         {"1": "Q2_G", "2": "3V3", "3": "HEAD_SW"}, "P-channel MOSFET, SOT-23"),
    part("Q3", "2N7002", "Transistor_FET:2N7002", SOT23, "head",
         {"1": "EN", "2": "GND", "3": "Q2_G"}, "N-channel MOSFET, SOT-23"),
    res("R7", "100k", "Q2_G", "3V3", "head"),
    part("F2", "100mA PTC", "Device:Polyfuse", "Fuse:Fuse_1206_3216Metric", "head",
         {"1": "HEAD_SW", "2": "HEAD_3V3"}, "1206 resettable fuse, about 0.1 A hold"),
    cap("C8", "1uF", "HEAD_3V3", "head", "0603 10 V X5R or better"),
    res("R8", "10k", "ENC_A_CABLE", "HEAD_3V3", "head"),
    res("R9", "10k", "ENC_B_CABLE", "HEAD_3V3", "head"),
    res("R10", "4k7", "PIPE_CABLE", "HEAD_3V3", "head"),
    res("R11", "1k", "ENC_A_CABLE", "ENC_A", "head"),
    res("R12", "1k", "ENC_B_CABLE", "ENC_B", "head"),
    res("R13", "100R", "PIPE_CABLE", "PIPE", "head"),
    part("U3", "SRV05-4", "Power_Protection:SRV05-4", "Package_TO_SOT_SMD:SOT-23-6", "head",
         {"1": "ENC_A_CABLE", "2": "GND", "3": "ENC_B_CABLE", "4": "PIPE_CABLE",
          "5": "3V3", "6": "HEAD_3V3"}, "ESD protection array, SOT-23-6"),
    # Room sensor
    part("J5", "ROOM SENSOR", "Connector_Generic:Conn_01x04",
         "Connector_JST:JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal", "sensor",
         {"1": "GND", "2": "3V3", "3": "SDA", "4": "SCL"}, "JST SH 4-pin, side entry"),
]

HOLES = ["H1", "H2", "H3", "H4"]


def nets():
    out = {}
    for p in PARTS:
        for pin, net in p["pins"].items():
            if net:
                out.setdefault(net, []).append((p["ref"], pin))
    return out


if __name__ == "__main__":
    single = {n: c for n, c in nets().items() if len(c) < 2}
    assert not single, f"nets with one pin: {single}"
    for name, pins in sorted(nets().items()):
        print(f"{name:12} " + " ".join(f"{r}.{p}" for r, p in pins))
