"""Writes wall-box.kicad_sch from circuit.py, for KiCad 7 or later."""
import re
import uuid
from pathlib import Path

from circuit import BLOCKS, PARTS, nets

LIB = Path("/usr/share/kicad/symbols")
HERE = Path(__file__).parent
SPACE = uuid.UUID("6f0c3c0e-6a43-4a5e-9a52-1f3f6f1f2b10")
FONT = "(effects (font (size 1.27 1.27))"

# block -> top left corner on an A3 sheet, and how its parts are spaced
AREAS = {
    "power": (12, 14), "usb": (310, 14), "supply": (458, 14),
    "mcu": (12, 132), "sensor": (350, 132),
    "motor": (12, 260), "head": (300, 260),
}
SIZES = {"power": (290, 110), "usb": (140, 110), "supply": (120, 110),
         "mcu": (330, 120), "sensor": (228, 120), "motor": (280, 120), "head": (278, 108)}


def uid(name):
    """The same part gets the same id each time, so the board stays linked."""
    return str(uuid.uuid5(SPACE, name))


def block_at(text, start):
    depth = 0
    quoted = False
    for i in range(start, len(text)):
        c = text[i]
        if c == '"' and text[i - 1] != "\\":
            quoted = not quoted
        elif not quoted and c == "(":
            depth += 1
        elif not quoted and c == ")":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
    raise ValueError("unbalanced")


def load_symbol(lib_id):
    lib, name = lib_id.split(":")
    text = ((HERE if lib == "wall-box" else LIB) / f"{lib}.kicad_sym").read_text()
    body = block_at(text, text.index(f'(symbol "{name}"'))
    base = re.search(r'\(extends "([^"]+)"\)', body)
    if base:
        parent = base.group(1)
        body = block_at(text, text.index(f'(symbol "{parent}"'))
        body = body.replace(f'"{parent}"', f'"{name}"').replace(f'"{parent}_', f'"{name}_')
    pins = {}
    for m in re.finditer(r"\(pin \w+ \w+", body):
        pin = block_at(body, m.start())
        x, y, a = map(float, re.search(r"\(at (\S+) (\S+) (\S+?)\)", pin).groups())
        pins[re.search(r'\(number "([^"]*)"', pin).group(1)] = (x, y, int(a))
    return body.replace(f'(symbol "{name}"', f'(symbol "{lib_id}"', 1), pins


def text(s, x, y, size=1.27, bold=False):
    s = s.replace("\n", "\\n").replace('"', '\\"')
    b = " bold" if bold else ""
    return (f'  (text "{s}" (at {x} {y} 0) (effects (font (size {size} {size}){b}) '
            f'(justify left bottom)) (uuid {uid("text" + s)}))\n')


def main():
    root = uid("root")
    libs, out = {}, []
    flags = {"CELL_IN", "GND", "HEAD_3V3", "VBAT", "VBUS"}
    parts = [dict(p) for p in PARTS]
    for i, net in enumerate(sorted(flags)):
        parts.append(dict(ref=f"#FLG{i + 1}", value="PWR_FLAG", symbol="power:PWR_FLAG",
                          footprint="", block="sensor", pins={"1": net}, desc="", lcsc="", fit=True))

    for name, (x0, y0) in AREAS.items():
        w, h = SIZES[name]
        out.append(f'  (rectangle (start {x0} {y0}) (end {x0 + w} {y0 + h}) (stroke (width 0.2) '
                   f'(type default)) (fill (type none)) (uuid {uid("box" + name)}))\n')
        title, note = BLOCKS[name]
        out.append(text(title, x0 + 3, y0 + 6, 2.2, True))
        lines = note.count("\n") + 1
        out.append(text(note, x0 + 3, y0 + h - 2, 1.27) if lines else "")
        x, y, deep = x0 + 20.0, y0 + 26.0, 0.0
        for p in [q for q in parts if q["block"] == name]:
            body, pins = load_symbol(p["symbol"])
            libs[p["symbol"]] = body
            xs = [v[0] for v in pins.values()]
            ys = [v[1] for v in pins.values()]
            half_w, half_h = max(map(abs, xs)), max(map(abs, ys))
            step = 2 * half_w + 34 if half_w > 1 else 17
            if x + half_w + (14 if half_w > 1 else 4) > x0 + w:
                x, y, deep = x0 + 20.0, y + deep + 21.0, 0.0
            cx = round((x + half_w) / 1.27) * 1.27
            cy = round((y + half_h) / 1.27) * 1.27
            deep = max(deep, 2 * half_h)
            x += step
            fit = "yes" if p["fit"] else "no"
            above = cy - half_h - 2.5 if half_w > 1 else cy - 1.3
            if any(a == 270 for _, _, a in pins.values()) and half_w > 1:
                above -= 9
            tx = cx if half_w > 1 else cx + 2.2
            just = "" if half_w > 1 else " (justify left)"
            hide = " hide" if p["ref"].startswith("#") else ""
            s = [f'  (symbol (lib_id "{p["symbol"]}") (at {cx:.2f} {cy:.2f} 0) (unit 1) (in_bom {fit}) '
                 f'(on_board {"no" if hide else "yes"}) (dnp no) (uuid {uid(p["ref"])})\n',
                 f'    (property "Reference" "{p["ref"]}" (at {tx:.2f} {above:.2f} 0) {FONT}{just}{hide}))\n',
                 f'    (property "Value" "{p["value"]}" (at {tx:.2f} {above + 2:.2f} 0) {FONT}{just}{hide}))\n',
                 f'    (property "Footprint" "{p["footprint"]}" (at {cx:.2f} {cy:.2f} 0) {FONT} hide))\n',
                 f'    (property "Datasheet" "" (at {cx:.2f} {cy:.2f} 0) {FONT} hide))\n',
                 f'    (property "Description" "{p["desc"]}" (at {cx:.2f} {cy:.2f} 0) {FONT} hide))\n',
                 f'    (property "LCSC" "{p["lcsc"]}" (at {cx:.2f} {cy:.2f} 0) {FONT} hide))\n']
            s += [f'    (pin "{n}" (uuid {uid(p["ref"] + "." + n)}))\n' for n in pins]
            s.append(f'    (instances (project "wall-box" (path "/{root}" (reference "{p["ref"]}") (unit 1))))\n  )\n')
            out.append("".join(s))
            seen = set()
            for n, (px, py, a) in pins.items():
                at = (round(cx + px, 2), round(cy - py, 2))
                if at in seen:
                    continue
                seen.add(at)
                net = p["pins"].get(n)
                if net is None:
                    out.append(f'  (no_connect (at {at[0]} {at[1]}) (uuid {uid("nc" + p["ref"] + n)}))\n')
                    continue
                turn = {0: 180, 180: 0, 90: 270, 270: 90}[a]
                j = "right" if turn in (180, 270) else "left"
                out.append(f'  (label "{net}" (at {at[0]} {at[1]} {turn}) (effects (font (size 1.27 1.27)) '
                           f'(justify {j} bottom)) (uuid {uid("l" + p["ref"] + n)}))\n')

    doc = ('(kicad_sch (version 20230121) (generator ha_trv)\n'
           f'  (uuid {root})\n  (paper "A2")\n'
           '  (title_block (title "Radiator wall box") (rev "B, untested")\n'
           '    (comment 1 "Generated from circuit.py. Have the battery side checked before ordering."))\n'
           "  (lib_symbols\n" + "\n".join(libs.values()) + "\n  )\n" + "".join(out)
           + '  (sheet_instances (path "/" (page "1")))\n)\n')
    (HERE / "wall-box.kicad_sch").write_text(doc)


if __name__ == "__main__":
    nets()
    main()
