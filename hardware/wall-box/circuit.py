"""The wall box circuit: every part and what each of its pins connects to.

The schematic, the board and the order files are all generated from this file.
"""

R0603 = "Resistor_SMD:R_0603_1608Metric"
R1206 = "Resistor_SMD:R_1206_3216Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
SOT23 = "Package_TO_SOT_SMD:SOT-23"
NC = None

# JLCPCB / LCSC part numbers, checked for stock and pin order on 24 December 2026
BY_VALUE = {
    "100k": "C25803", "10k": "C25804", "4k7": "C23162", "1k": "C21190", "100R": "C22775",
    "5k1": "C23186", "1k5": "C22843", "1k2": "C22765", "68k": "C23231", "1M": "C22935", "220R": "C22962",
    "1R": "C17928", "10uF": "C15850", "22uF": "C45783", "100nF": "C14663", "2.2uF": "C23630",
    "10nF": "C57112", "1uF": "C15849", "AO3401A": "C15127", "2N7002": "C8545",
}
LCSC = {
    "J1": "C131337", "J2": "C165948", "J3": "C158012", "J4": "C86577", "F1": "C70065",
    "U1": "C5366877", "U2": "C140288", "U3": "C841192", "U4": "C50506", "U5": "C2836319",
    "U6": "C2827654", "U7": "C2909890", "D1": "C2286", "D2": "C2290", "SW1": "C318884", "SW2": "C318884",
}

# block -> title and note printed on the schematic
BLOCKS = {
    "power": ("Cell and charger", "The cell's own fuse and the 45 C cut-off are in the lead to J1.\n"
              "Q1 blocks a reversed cell while USB is unplugged.\n"
              "U2 charges at about 0.74 A. It stops when the J3 probe is hot or missing, or after about 9 hours."),
    "usb": ("USB-C", ""),
    "supply": ("3.3 V supply", ""),
    "mcu": ("Radio and processor", "Hold - while plugging in USB to load firmware."),
    "motor": ("Motor driver", "Current limit = 0.2 V / resistance at AISEN.\n"
              "R20 alone: 0.2 A. Bridge JP1: 0.4 A. Bridge JP1 and JP2: 0.6 A."),
    "head": ("Valve head", "Not Ethernet. HEAD_3V3 is on only while MOT_EN is high.\n"
             "U5 clamps static picked up by the cable."),
    "sensor": ("Room sensor", "Address 0x44."),
}


def part(ref, value, symbol, footprint, block, pins, desc, fit=True):
    return dict(ref=ref, value=value, symbol=symbol, footprint=footprint, block=block, pins=pins,
                desc=desc, lcsc=(LCSC.get(ref) or BY_VALUE.get(value, "")) if fit else "", fit=fit)


def res(ref, value, a, b, block, desc="0603 1%", fp=R0603):
    return part(ref, value, "Device:R", fp, block, {"1": a, "2": b}, desc)


def cap(ref, value, a, block, desc="0603 X7R", fp=C0603, b="GND"):
    return part(ref, value, "Device:C", fp, block, {"1": a, "2": b}, desc)


def button(ref, value, net):
    return part(ref, value, "Switch:SW_Push", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A", "mcu",
                {"1": net, "2": "GND"}, "XKB TS-1187A-B-A-B push button, 1.5 mm high")


def led(ref, value, net):
    return part(ref, value, "Device:LED", "LED_SMD:LED_0603_1608Metric", "mcu",
                {"1": "GND", "2": net}, f"0603 LED, {value.lower()}")


def jumper(ref, value, net):
    return part(ref, value, "Jumper:SolderJumper_2_Open",
                "Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm", "motor",
                {"1": "AISEN", "2": net}, "Solder bridge", fit=False)


BIG = "0805 10 V X5R or better"
SENSE = "1206 1%, 0.25 W or more"
PARTS = [
    # Cell and charger
    part("J1", "CELL", "Connector_Generic:Conn_01x02",
         "Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical", "power",
         {"1": "CELL_IN", "2": "GND"}, "JST PH 2-pin, upright, through-hole"),
    part("Q1", "AO3401A", "Transistor_FET:AO3401A", SOT23, "power",
         {"1": "Q1_G", "2": "VBAT", "3": "CELL_IN"}, "P-channel MOSFET, SOT-23"),
    res("R1", "100k", "Q1_G", "GND", "power"),
    cap("C1", "10uF", "VBAT", "power", BIG, C0805),
    part("U2", "BQ24072RGTR", "Battery_Management:BQ24072RGT",
         "Package_DFN_QFN:VQFN-16-1EP_3x3mm_P0.5mm_EP1.6x1.6mm_ThermalVias", "power",
         {"1": "TS", "2": "VBAT", "3": "VBAT", "4": "GND", "5": "EN2", "6": "GND", "7": "USB_OK", "8": "GND",
          "9": "CHARGING", "10": "SYS", "11": "SYS", "12": "ILIM", "13": "VBUS", "14": "TMR", "15": "GND",
          "16": "ISET", "17": "GND"}, "Li-ion charger, VQFN-16"),
    res("R4", "1k5", "ILIM", "GND", "power"),
    res("R5", "1k2", "ISET", "GND", "power"),
    res("R6", "68k", "TMR", "GND", "power"),
    res("R7", "10k", "VBUS", "EN2", "power"),
    cap("C3", "10uF", "SYS", "power", BIG, C0805),
    part("J3", "CELL PROBE", "Connector_Generic:Conn_01x02",
         "Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical", "power",
         {"1": "TS", "2": "GND"}, "JST XH 2-pin, upright, through-hole"),
    # USB-C
    part("J2", "USB-C", "Connector:USB_C_Receptacle_USB2.0_16P",
         "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12", "usb",
         {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "S1": "GND",
          "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS", "A5": "CC1", "B5": "CC2",
          "A6": "USB_P", "B6": "USB_P", "A7": "USB_N", "B7": "USB_N", "A8": NC, "B8": NC},
         "USB-C socket, 16-pin, Korean Hroparts TYPE-C-31-M-12"),
    res("R2", "5k1", "CC1", "GND", "usb"),
    res("R3", "5k1", "CC2", "GND", "usb"),
    cap("C2", "10uF", "VBUS", "usb", BIG, C0805),
    part("U6", "USBLC6-2SC6", "Power_Protection:USBLC6-2SC6", "Package_TO_SOT_SMD:SOT-23-6", "usb",
         {"1": "USB_P", "2": "GND", "3": "USB_N", "4": "USB_N", "5": "VBUS", "6": "USB_P"},
         "ESD protection, SOT-23-6"),
    # 3.3 V supply
    part("U3", "RT9080-33GJ5", "Regulator_Linear:AP2112K-3.3", "Package_TO_SOT_SMD:TSOT-23-5", "supply",
         {"1": "SYS", "2": "GND", "3": "SYS", "4": NC, "5": "3V3"}, "3.3 V regulator, 0.6 A, TSOT-23-5"),
    cap("C4", "1uF", "SYS", "supply", "0603 10 V X5R or better"),
    cap("C5", "22uF", "3V3", "supply", BIG, C0805),
    # Radio and processor
    part("U1", "ESP32-C6-WROOM-1-N8", "wall-box:ESP32-C6-WROOM-1", "wall-box:ESP32-C6-WROOM-1", "mcu",
         {"1": "GND", "2": "3V3", "3": "RESET", "4": NC, "5": "PIPE", "6": "CHARGING", "7": "USB_OK",
          "8": "CELL_SENSE", "9": "MOT_SENSE", "10": "IO8", "11": "LED_RED", "12": "LED_WHITE",
          "13": "USB_N", "14": "USB_P", "15": "BTN_DOWN", "16": "SDA", "17": "SCL", "18": "MOT_IN1",
          "19": "MOT_IN2", "20": "MOT_EN", "21": "BTN_UP", "22": NC, "23": NC, "24": "RXD", "25": "TXD",
          "26": "ENC_B", "27": "ENC_A", "28": "GND", "29": "GND"}, "ESP32-C6 module, 8 MB, PCB antenna"),
    cap("C6", "100nF", "3V3", "mcu"),
    cap("C7", "10uF", "3V3", "mcu", BIG, C0805),
    res("R8", "10k", "3V3", "RESET", "mcu"),
    cap("C8", "1uF", "RESET", "mcu", "0603 10 V X5R or better"),
    res("R9", "10k", "3V3", "IO8", "mcu"),
    res("R10", "10k", "3V3", "BTN_UP", "mcu"),
    res("R11", "10k", "3V3", "BTN_DOWN", "mcu"),
    button("SW1", "+", "BTN_UP"),
    button("SW2", "-", "BTN_DOWN"),
    res("R12", "1k", "LED_RED", "RED_A", "mcu"),
    led("D1", "Red", "RED_A"),
    res("R13", "220R", "LED_WHITE", "WHITE_A", "mcu"),
    led("D2", "White", "WHITE_A"),
    res("R14", "1M", "VBAT", "CELL_SENSE", "mcu"),
    res("R15", "1M", "CELL_SENSE", "GND", "mcu"),
    cap("C9", "100nF", "CELL_SENSE", "mcu"),
    part("TP1", "TX", "Connector:TestPoint", "TestPoint:TestPoint_Pad_D1.0mm", "mcu", {"1": "TXD"},
         "Test pad", fit=False),
    part("TP2", "RX", "Connector:TestPoint", "TestPoint:TestPoint_Pad_D1.0mm", "mcu", {"1": "RXD"},
         "Test pad", fit=False),
    # Motor driver
    part("U4", "DRV8833PWP", "Driver_Motor:DRV8833PWP",
         "Package_SO:HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm_Mask2.46x2.31mm_ThermalVias", "motor",
         {"1": "MOT_EN", "2": "MOTOR_A", "3": "AISEN", "4": "MOTOR_B", "5": NC, "6": "GND", "7": NC,
          "8": NC, "9": "GND", "10": "GND", "11": "VCP", "12": "SYS", "13": "GND", "14": "VINT",
          "15": "MOT_IN2", "16": "MOT_IN1", "17": "GND"}, "Dual H-bridge, HTSSOP-16"),
    cap("C10", "10uF", "SYS", "motor", BIG, C0805),
    cap("C11", "100nF", "SYS", "motor"),
    cap("C12", "2.2uF", "VINT", "motor", "0603 10 V X5R or better"),
    cap("C13", "10nF", "VCP", "motor", b="SYS"),
    res("R16", "100k", "MOT_EN", "GND", "motor"),
    res("R20", "1R", "AISEN", "GND", "motor", SENSE, R1206),
    res("R21", "1R", "LIM1", "GND", "motor", SENSE, R1206),
    res("R22", "1R", "LIM2", "GND", "motor", SENSE, R1206),
    jumper("JP1", "0.4A", "LIM1"),
    jumper("JP2", "0.6A", "LIM2"),
    res("R17", "1k", "AISEN", "MOT_SENSE", "motor"),
    cap("C14", "100nF", "MOT_SENSE", "motor"),
    # Valve head
    part("J4", "VALVE HEAD", "Connector:RJ45",
         "wall-box:RJ45_Connfly_DS1128-05_Horizontal", "head",
         {"1": "MOTOR_A", "2": "MOTOR_B", "3": "ENC_A_CABLE", "4": "ENC_B_CABLE",
          "5": "HEAD_3V3", "6": "GND", "7": "PIPE_CABLE", "8": "GND"},
         "RJ45 jack, unshielded, through-hole, Connfly DS1128-05-S8B8P"),
    part("Q2", "AO3401A", "Transistor_FET:AO3401A", SOT23, "head",
         {"1": "Q2_G", "2": "3V3", "3": "HEAD_SW"}, "P-channel MOSFET, SOT-23"),
    part("Q3", "2N7002", "Transistor_FET:2N7002", SOT23, "head",
         {"1": "MOT_EN", "2": "GND", "3": "Q2_G"}, "N-channel MOSFET, SOT-23"),
    res("R23", "100k", "Q2_G", "3V3", "head"),
    part("F1", "100mA PTC", "Device:Polyfuse", "Fuse:Fuse_1206_3216Metric", "head",
         {"1": "HEAD_SW", "2": "HEAD_3V3"}, "1206 resettable fuse, about 0.1 A hold"),
    cap("C15", "1uF", "HEAD_3V3", "head", "0603 10 V X5R or better"),
    res("R24", "10k", "ENC_A_CABLE", "HEAD_3V3", "head"),
    res("R25", "10k", "ENC_B_CABLE", "HEAD_3V3", "head"),
    res("R26", "4k7", "PIPE_CABLE", "HEAD_3V3", "head"),
    res("R27", "1k", "ENC_A_CABLE", "ENC_A", "head"),
    res("R28", "1k", "ENC_B_CABLE", "ENC_B", "head"),
    res("R29", "100R", "PIPE_CABLE", "PIPE", "head"),
    part("U5", "SRV05-4", "Power_Protection:SRV05-4", "Package_TO_SOT_SMD:SOT-23-6", "head",
         {"1": "ENC_A_CABLE", "2": "GND", "3": "ENC_B_CABLE", "4": "PIPE_CABLE",
          "5": "3V3", "6": "HEAD_3V3"}, "ESD protection array, SOT-23-6"),
    # Room sensor
    part("U7", "SHT40-AD1B", "Sensor_Humidity:SHT4x",
         "Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad", "sensor",
         {"1": "SDA", "2": "SCL", "3": "3V3", "4": "GND"}, "Temperature and humidity sensor, DFN-4"),
    cap("C16", "100nF", "3V3", "sensor"),
    res("R18", "10k", "SDA", "3V3", "sensor"),
    res("R19", "10k", "SCL", "3V3", "sensor"),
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
    refs = [p["ref"] for p in PARTS]
    assert len(refs) == len(set(refs)), "a part number is used twice"
    single = {n: c for n, c in nets().items() if len(c) < 2}
    assert set(single) <= {"TXD", "RXD"} or not single, f"nets with one pin: {single}"
    missing = [p["ref"] for p in PARTS if p["fit"] and not p["lcsc"]]
    assert not missing, f"no part number: {missing}"
    for name, pins in sorted(nets().items()):
        print(f"{name:12} " + " ".join(f"{r}.{p}" for r, p in pins))
