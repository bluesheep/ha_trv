"""The wall box circuit: every part and what each of its pins connects to.

Three bought modules plug into sockets. Everything else is through-hole.
The schematic, the board and the order files are all generated from this file.
"""

R762 = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal"
WIRES = "Connector_Wire:SolderWire-0.25sqmm_1x02_P4.2mm_D0.65mm_OD1.7mm_Relief"
NC = None

# What each signal uses on the FireBeetle, by IO number. The buttons can wake it only from IO0 to IO7,
# and sense needs IO1 to IO6
IO = {
    "MOT_IN1": 7, "MOT_IN2": 6, "MOT_EN": 15, "MOT_SENSE": 2, "ENC_A": 14, "ENC_B": 4, "PIPE": 3,
    "SDA": 19, "SCL": 20, "BTN_UP": 5, "BTN_DOWN": 1, "LED_RED": 21, "LED_WHITE": 22, "SW_EN": 18,
}
# The FireBeetle's two rows as they sit here: face down, USB at the foot. Listed from the antenna end.
# The left row also has IO19, IO20, GND and 3V3, but the module joins them to the right row's
LEFT = [17, 16, 8, 14, NC, 1, 18, 9, NC, NC, 21, 22, 23, NC, NC, NC, NC, "RST"]
RIGHT = [NC, 7, 6, 15, NC, 2, 3, 4, 5, 19, 20, "GND", "3V3", "VIN"]

# block -> title and note printed on the schematic
BLOCKS = {
    "power": ("Battery lead", "The pouch plugs into J1. A short lead from J2 goes on to the FireBeetle's battery socket.\n"
              "F1 and the 45 C cut-off (wired to J3) are in series, so they act on charging and on use.\n"
              "Battery - is not joined to GND here: the FireBeetle's reversed-battery protection sits between them."),
    "mcu": ("FireBeetle 2 ESP32-C6", "Plugs in face down. J5 and J6 are its two rows, from the antenna end.\n"
            "It holds the radio, USB-C, 0.54 A charger and 3.3 V supply."),
    "motor": ("Motor driver module (Adafruit 3297)", "Remove the module's own resistor A first.\n"
              "Current limit = 0.2 V / R9: 1 ohm gives 0.2 A, and 0.47 ohm gives 0.43 A."),
    "head": ("Valve head", "Not Ethernet. Switched on only for a move or a reading."),
    "sensor": ("Room sensor module (Adafruit 4885)", "Switched off between readings, as it draws about 0.2 mA."),
}


def part(ref, value, symbol, footprint, block, pins, desc, fit=True):
    return dict(ref=ref, value=value, symbol=symbol, footprint=footprint, block=block, pins=pins,
                desc=desc, lcsc="", fit=fit)


def res(ref, value, a, b, block, desc="0.25 W, 1%", fit=True):
    return part(ref, value, "Device:R", R762, block, {"1": a, "2": b}, desc, fit)


def cap(ref, value, a, block, desc, b="GND"):
    return part(ref, value, "Device:C", "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm", block, {"1": a, "2": b}, desc)


def socket(ref, value, nets_, block, desc):
    n = len(nets_)
    return part(ref, value, f"Connector_Generic:Conn_01x{n:02d}",
                f"Connector_PinSocket_2.54mm:PinSocket_1x{n:02d}_P2.54mm_Vertical", block,
                {str(i + 1): net for i, net in enumerate(nets_)}, desc)


def button(ref, value, net):
    return part(ref, value, "Switch:SW_Push", "Button_Switch_THT:SW_PUSH_6mm_H5mm", "mcu",
                {"1": net, "2": "GND"}, "6 x 6 mm push button, 5 mm high")


def led(ref, value, net):
    return part(ref, value, "Device:LED", "LED_THT:LED_D3.0mm", "mcu", {"1": "GND", "2": net},
                f"3 mm LED, {value.lower()}")


SIGNAL = {io: name for name, io in IO.items()}


def row(pins):
    return [p if p in ("GND", "3V3") else SIGNAL.get(p) for p in pins]


PARTS = [
    # Battery lead
    part("J1", "POUCH", "Connector_Generic:Conn_01x02", "Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical",
         "power", {"1": "BAT_IN", "2": "BAT_N"}, "JST PH 2-pin, upright"),
    part("F1", "1A fast", "Device:Fuse", "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
         "power", {"1": "BAT_IN", "2": "BAT_F"}, "PICO II 1 A fuse, soldered in"),
    part("J3", "45C CUT-OFF", "Connector_Generic:Conn_01x02", WIRES, "power",
         {"1": "BAT_F", "2": "BAT_P"}, "Leads of the KSD9700 cut-off"),
    part("J2", "TO FIREBEETLE", "Connector_Generic:Conn_01x02", WIRES, "power",
         {"1": "BAT_P", "2": "BAT_N"}, "Lead with a JST PH plug"),
    # FireBeetle, buttons and lights
    socket("J5", "FIREBEETLE LEFT", row(LEFT), "mcu", "18-way socket, 2.54 mm"),
    socket("J6", "FIREBEETLE RIGHT", row(RIGHT), "mcu", "14-way socket, 2.54 mm"),
    button("SW1", "+", "BTN_UP"),
    button("SW2", "-", "BTN_DOWN"),
    res("R13", "1k", "LED_RED", "RED_A", "mcu"),
    led("D1", "Red", "RED_A"),
    res("R14", "220R", "LED_WHITE", "WHITE_A", "mcu"),
    led("D2", "White", "WHITE_A"),
    # Motor driver
    socket("J7", "DRIVER LOGIC", ["MOT_IN1", "MOT_IN2", "MOT_EN", NC, NC, NC, "GND", "BAT_P"], "motor",
           "8-way socket, 2.54 mm. AIN1 AIN2 SLP BIN2 BIN1 FLT GND VM. The chip holds BIN1 and BIN2 low"),
    socket("J8", "DRIVER OUTPUT", ["MOTOR_A", "MOTOR_B", NC, NC, "AISEN", NC], "motor",
           "6-way socket, 2.54 mm. AOUT1 AOUT2 BOUT2 BOUT1 AS BS"),
    res("R9", "1R", "AISEN", "GND", "motor", "0.25 W, 1%. Sets the motor's current limit"),
    res("R12", "1k", "AISEN", "MOT_SENSE", "motor"),
    cap("C2", "100nF", "MOT_SENSE", "motor", "Ceramic, 2.5 mm pitch"),
    # Switched supply for the valve head and the room sensor
    part("Q1", "BC327-40", "Transistor_BJT:BC327", "Package_TO_SOT_THT:TO-92_Inline_Wide", "head",
         {"1": "SW_3V3", "2": "Q1_B", "3": "3V3"}, "PNP transistor, TO-92"),
    res("R1", "10k", "SW_EN", "Q1_B", "head"),
    res("R2", "100k", "Q1_B", "3V3", "head"),
    part("F2", "100mA PTC", "Device:Polyfuse", "Capacitor_THT:C_Disc_D7.5mm_W2.5mm_P5.00mm", "head",
         {"1": "SW_3V3", "2": "HEAD_3V3"}, "Resettable fuse, 0.1 A hold, such as MF-R010"),
    cap("C1", "1uF", "HEAD_3V3", "head", "Ceramic, 10 V or more, 2.5 mm pitch"),
    part("J4", "VALVE HEAD", "Connector:RJ45", "wall-box:RJ45_Connfly_DS1128-05_Horizontal", "head",
         {"1": "MOTOR_A", "2": "MOTOR_B", "3": "ENC_A_CABLE", "4": "ENC_B_CABLE",
          "5": "HEAD_3V3", "6": "GND", "7": "PIPE_CABLE", "8": "GND"},
         "RJ45 jack, unshielded: Connfly DS1128-05-S8B8P or Amphenol 54602-908LF"),
    res("R3", "10k", "HEAD_3V3", "ENC_A_CABLE", "head"),
    res("R4", "10k", "HEAD_3V3", "ENC_B_CABLE", "head"),
    res("R5", "4k7", "HEAD_3V3", "PIPE_CABLE", "head"),
    res("R6", "1k", "ENC_A", "ENC_A_CABLE", "head"),
    res("R7", "1k", "ENC_B", "ENC_B_CABLE", "head"),
    res("R8", "470R", "PIPE", "PIPE_CABLE", "head"),
    # Room sensor
    socket("J9", "ROOM SENSOR", ["SDA", "SCL", "GND", NC, "SW_3V3"], "sensor",
           "5-way socket, 2.54 mm. SDA SCL GND 3Vo VIN"),
]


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
    assert not single, f"nets with one pin: {single}"
    assert len(set(IO.values())) == len(IO), "an IO is used twice"
    assert 1 <= IO["MOT_SENSE"] <= 6, "that IO can't measure a voltage"
    assert max(IO["BTN_UP"], IO["BTN_DOWN"]) <= 7, "that IO can't wake it from deep sleep"
    assert set(IO.values()) <= {p for p in LEFT + RIGHT if isinstance(p, int)}, "that IO isn't on a header"
    for name, pins in sorted(nets().items()):
        print(f"{name:12} " + " ".join(f"{r}.{p}" for r, p in pins))
