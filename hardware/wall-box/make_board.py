"""Places the parts of circuit.py on the wall box carrier board, routes and checks it.

Run with KiCad's own Python:  /usr/bin/python3 make_board.py
Tracks are wide and nearly all on the back, so the board can be etched at home. The few on the
front stand for wire links. The routing is kept in routes.txt. After moving a part, route again:
  /usr/bin/python3 make_board.py export > in.txt
  g++ -O2 -std=c++17 -o route route.cpp && ./route < in.txt > routes.txt
Positions are in the wall box's own mm: x from its middle, z up from its foot, seen from the front.
"""
import json
import math
import re
import sys
from pathlib import Path

import pcbnew
from pcbnew import FromMM, ToMM, VECTOR2I

from circuit import PARTS, nets
from make_schematic import uid

HERE = Path(__file__).parent
FOOTPRINTS = Path("/usr/share/kicad/footprints")
X0, Z0 = -49.7, 5.6                  # the board's lower left corner
PAGE = 20.0                          # margin from the corner of the page, so that the etching sheet prints whole
W, H = 93.3, 56.3                    # overall
TONGUE_W, BODY_H = 32.5, 37.8        # an L: the tall part is behind the FireBeetle, with a lane for tracks
HOLES = [(-38.7, 36.3), (-9.0, 8.9), (40.7, 36.3)]
RESTS = [(-36.2, 54.5), (0, 34.1), (0, 18.2), (28, 12)]    # the box's posts press on the back here
WIDTH = {0: 0.5, 1: 0.8, 2: 1.0}
GAP = 0.35
LINK_PAD, LINK_DRILL = 1.8, 0.9
WIDE = {"BAT_IN", "BAT_F", "BAT_P", "BAT_N"}
MIDDLE = {"3V3", "SW_3V3", "HEAD_3V3", "MOTOR_A", "MOTOR_B", "AISEN"}

# ref: x and z of pin 1, turn in degrees
PLACE = {
    # The FireBeetle: rows 22.86 mm apart, antenna end up
    "J5": (-47.63, 60.23, 0), "J6": (-24.77, 60.23, 0),
    # Battery lead
    "J1": (-14.4, 33.2, 0), "F1": (-20.6, 28.4, 0), "J3": (-12.2, 24.4, 0), "J2": (-20.2, 24.4, 0),
    # Buttons and lights, in line down the front
    "SW1": (-3.25, 36.35, 0), "SW2": (-3.25, 20.45, 0), "D1": (-2.7, 27.4, 270), "D2": (2.7, 27.4, 270),
    "R13": (-41.6, 46.2, 0), "R14": (-41.6, 43.0, 0),
    # Motor driver: 25.4 x 17.78 mm, over the cable socket
    "J7": (21.81, 41.04, 90), "J8": (24.35, 28.34, 90),
    "R9": (34.6, 31.8, 180), "R12": (34.8, 35.0, 180), "C2": (24.2, 35.6, 270),
    # Switched supply and valve head
    "Q1": (-4.6, 11.6, 0), "R1": (-23.6, 11.4, 0), "R2": (-23.6, 8.2, 0),
    "F2": (2.2, 7.6, 0), "C1": (20.6, 35.4, 270),
    "J4": (12.0, 21.5, 0),
    "R6": (6.8, 35.4, 270), "R3": (10.0, 35.4, 270), "R7": (16.4, 35.4, 270), "R4": (13.2, 35.4, 270),
    "R8": (25.2, 25.3, 0), "R5": (25.2, 22.3, 0),
    # Room sensor: 25.4 x 17.78 mm, upside down so that its pins are at the top
    "J9": (32.02, 19.44, 90),
}
LABELS = [  # text, x, z, size, turn
    ("+", -18.4, 33.2, 1.4, 0), ("-", -8.6, 33.2, 1.4, 0), ("POUCH", -13.4, 36.9, 1.0, 0),
    ("1A", -15.5, 28.4, 1.0, 0), ("+", -22.1, 24.4, 1.2, 0), ("-", -14.2, 24.4, 1.0, 0),
    ("FIREBEETLE", -18.1, 18.4, 1.0, 90), ("45C CUT-OFF", -10.1, 18.4, 1.0, 90),
    ("RED", -6.4, 26.1, 0.9, 0), ("WHITE", 7.4, 26.1, 0.9, 0),
    ("Q1", -6.8, 11.6, 1.0, 0), ("F2", 4.7, 10.2, 1.0, 0), ("C1", 20.6, 37.6, 1.0, 0), ("C2", 24.2, 37.8, 1.0, 0),
    ("VALVE HEAD", 16.4, 12.6, 1.3, 0), ("NOT ETHERNET", 16.4, 10.2, 1.3, 0),
    ("FIREBEETLE FACE DOWN", -36.2, 51.6, 1.0, 0), ("ANTENNA UP", -36.2, 57.6, 1.0, 0),
    ("USB DOWN", -36.2, 8.6, 1.0, 0),
    ("DRIVER", 31.0, 38.1, 1.0, 0), ("SENSOR", 37.2, 14.6, 1.0, 0),
    ("ha_trv carrier rev C", -36.2, 11.6, 1.0, 0), ("UNTESTED", -36.2, 14.0, 1.0, 0),
]


def at(x, z):
    return VECTOR2I(FromMM(PAGE + x - X0), FromMM(PAGE + H - (z - Z0)))


def back(p):
    """KiCad point -> mm from the board's lower left corner, as the router uses."""
    return ToMM(p.x) - PAGE, PAGE + H - ToMM(p.y)


def add_text(board, words, x, z, size, turn, layer=pcbnew.F_SilkS):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(words)
    t.SetPosition(at(x, z))
    t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(FromMM(size), FromMM(size)))
    t.SetTextThickness(FromMM(size * 0.15))
    t.SetTextAngleDegrees(turn)
    board.Add(t)


def write_project():
    base = dict(bus_width=12, clearance=GAP - 0.02, diff_pair_gap=0.25, diff_pair_via_gap=0.25,
                diff_pair_width=0.2, line_style=0, microvia_diameter=0.3, microvia_drill=0.1,
                pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)",
                via_diameter=LINK_PAD, via_drill=LINK_DRILL, wire_width=6, track_width=WIDTH[0])
    rules = dict(min_clearance=GAP - 0.02, min_copper_edge_clearance=0.45, min_track_width=0.49,
                 min_via_diameter=1.5, min_through_hole_diameter=0.6, min_hole_clearance=0.25,
                 min_hole_to_hole=0.5, min_via_annular_width=0.2)
    quiet = dict(courtyards_overlap="ignore", lib_footprint_issues="ignore", lib_footprint_mismatch="ignore")
    doc = {"board": {"design_settings": {"rules": rules, "rule_severities": quiet}},
           "meta": {"filename": "wall-box.kicad_pro", "version": 1},
           "net_settings": {"classes": [dict(base, name="Default")], "meta": {"version": 3}}}
    (HERE / "wall-box.kicad_pro").write_text(json.dumps(doc, indent=2) + "\n")


def keepout(board, x, z, r):
    ko = pcbnew.ZONE(board)
    ko.SetIsRuleArea(True)
    for no in (ko.SetDoNotAllowTracks, ko.SetDoNotAllowVias, ko.SetDoNotAllowCopperPour):
        no(True)
    ko.SetDoNotAllowPads(False)
    ko.SetDoNotAllowFootprints(False)
    both = pcbnew.LSET()
    both.AddLayer(pcbnew.F_Cu)
    both.AddLayer(pcbnew.B_Cu)
    ko.SetLayerSet(both)
    ko.Outline().NewOutline()
    for k in range(24):
        q = at(x + r * math.cos(math.pi * k / 12), z + r * math.sin(math.pi * k / 12))
        ko.Outline().Append(q.x, q.y)
    board.Add(ko)


def build():
    path = HERE / "wall-box.kicad_pcb"
    board = pcbnew.CreateEmptyBoard()
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(2)
    ds.m_MinClearance = FromMM(GAP - 0.02)
    ds.m_CopperEdgeClearance = FromMM(0.45)
    ds.m_NetSettings.m_DefaultNetClass.SetClearance(FromMM(GAP - 0.02))
    lookup = {}
    for name, pins in nets().items():
        item = pcbnew.NETINFO_ITEM(board, name)
        board.Add(item)
        for pin in pins:
            lookup[pin] = item
    for p in PARTS:
        lib, name = p["footprint"].split(":")
        fp = pcbnew.FootprintLoad(str((HERE if lib == "wall-box" else FOOTPRINTS) / f"{lib}.pretty"), name)
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(p["ref"])
        fp.SetValue(p["value"])
        fp.SetPath(pcbnew.KIID_PATH("/" + uid(p["ref"])))
        x, z, turn = PLACE[p["ref"]]
        fp.SetPosition(at(x, z))
        fp.SetOrientationDegrees(turn)
        fp.Reference().SetTextSize(VECTOR2I(FromMM(1.0), FromMM(1.0)))
        fp.Reference().SetTextThickness(FromMM(0.15))
        if p["ref"][0] == "R":                              # inside the resistor's outline
            fp.Reference().SetPosition((fp.Pads()[0].GetPosition() + fp.Pads()[1].GetPosition()) / 2)
        if p["ref"][0] in "JFCQD" and p["ref"] not in ("J5", "J6", "J7", "J8", "J9"):
            fp.Reference().SetLayer(pcbnew.F_Fab)
        if not p["fit"]:
            fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM)
        if p["ref"][:2] == "SW":                            # the other two legs are joined to these inside
            for pad in fp.Pads():
                if pad.GetPosition().x > fp.GetPosition().x + FromMM(1):
                    pad.SetNumber({"1": "3", "2": "4"}[pad.GetNumber()])
        board.Add(fp)
        for pad in fp.Pads():
            if (p["ref"], pad.GetNumber()) in lookup:
                pad.SetNet(lookup[(p["ref"], pad.GetNumber())])
    for i, (x, z) in enumerate(HOLES):
        fp = pcbnew.FootprintLoad(str(FOOTPRINTS / "MountingHole.pretty"), "MountingHole_2.7mm_M2.5")
        fp.SetReference(f"H{i + 1}")
        fp.Reference().SetVisible(False)
        fp.SetPosition(at(x, z))
        fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_BOARD_ONLY)
        board.Add(fp)
        keepout(board, x, z, 3.4)                           # screw heads must not touch copper
    corners = [(2.5, 0), (W, 0), (W, BODY_H), (TONGUE_W, BODY_H), (TONGUE_W, H), (0, H), (0, 2.5)]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(at(a[0] + X0, a[1] + Z0))
        s.SetEnd(at(b[0] + X0, b[1] + Z0))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(FromMM(0.1))
        board.Add(s)
    for t in LABELS:
        add_text(board, *t)
    pcbnew.SaveBoard(str(path), board)
    return path


def write_input(path):
    """Everything the router has to join or avoid, in mm from the lower left corner."""
    board = pcbnew.LoadBoard(str(path))
    names = sorted(nets())
    number = {n: i + 1 for i, n in enumerate(names)}
    lines = []

    def shape(pts, net, layers):
        lines.append(f"{net} {layers} 0 {len(pts)} " + " ".join(f"{x:.3f} {y:.3f}" for x, y in pts))

    def swell(pad, extra):
        poly = pcbnew.SHAPE_POLY_SET()
        pad.TransformShapeToPolygon(poly, pcbnew.B_Cu, FromMM(extra), FromMM(0.01))
        line = poly.Outline(0)
        return [back(line.CPoint(i)) for i in range(line.PointCount())]

    for pad in board.GetPads():
        net = number.get(pad.GetNetname(), -1)
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            shape(swell(pad, 0.4), -1, 3)
        elif net > 0:
            shape(swell(pad, 0), net, 2)
            shape(swell(pad, GAP), -1, 1)                   # links may not land on a part's pin
        else:
            shape(swell(pad, GAP), -1, 3)
    for z in board.Zones():
        o = z.Outline().Outline(0)
        shape([back(o.CPoint(i)) for i in range(o.PointCount())], -1, 3)
    for x, z in RESTS:                                      # no link's solder on a post
        shape([(x - X0 + 3.2 * math.cos(math.pi * k / 8), z - Z0 + 3.2 * math.sin(math.pi * k / 8)) for k in range(16)], -1, 1)
    shape([(TONGUE_W - 0.5, BODY_H - 0.5), (W, BODY_H - 0.5), (W, H), (TONGUE_W - 0.5, H)], -1, 3)
    cls = {**{n: 2 for n in WIDE}, **{n: 1 for n in MIDDLE}}
    return (f"{W} {H}\n{len(names)}\n" + "\n".join(f"{n} {cls.get(n, 0)}" for n in names)
            + f"\n{len(lines)}\n" + "\n".join(lines))


def finish(path, routes):
    board = pcbnew.LoadBoard(str(path))
    names = board.GetNetsByName()
    p = lambda x, y: at(x + X0, y + Z0)
    for line in routes.read_text().splitlines():
        kind, net, *v = line.split()
        v = [float(n) for n in v]
        if kind == "via":
            t = pcbnew.PCB_VIA(board)
            t.SetPosition(p(*v))
            t.SetWidth(FromMM(LINK_PAD))
            t.SetDrill(FromMM(LINK_DRILL))
        else:
            t = pcbnew.PCB_TRACK(board)
            t.SetLayer(pcbnew.B_Cu if v[0] else pcbnew.F_Cu)
            t.SetWidth(FromMM(v[1]))
            t.SetStart(p(v[2], v[3]))
            t.SetEnd(p(v[4], v[5]))
        t.SetNet(names[net])
        board.Add(t)
    z = pcbnew.ZONE(board)                                  # ground fills the rest of the back
    z.SetLayer(pcbnew.B_Cu)
    z.SetNet(names["GND"])
    o = z.Outline()
    o.NewOutline()
    top = 46.5 - Z0                                         # clear of the antenna
    for x, y in ((0.6, 0.6), (W - 0.6, 0.6), (W - 0.6, BODY_H - 0.6), (TONGUE_W - 0.6, BODY_H - 0.6),
                 (TONGUE_W - 0.6, top), (0.6, top)):
        q = p(x, y)
        o.Append(q.x, q.y)
    z.SetLocalClearance(FromMM(0.5))
    z.SetMinThickness(FromMM(0.5))
    z.SetThermalReliefGap(FromMM(0.5))
    z.SetThermalReliefSpokeWidth(FromMM(0.8))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(str(path), board)


def check(path, report=HERE / "drc.txt"):
    board = pcbnew.LoadBoard(str(path))
    pcbnew.WriteDRCReport(board, str(report), pcbnew.EDA_UNITS_MILLIMETRES, True)
    text = re.sub(r"\[lib_footprint_issues\].*\n.*\n.*\n", "", report.read_text())
    report.write_text(text)
    return text


if __name__ == "__main__":
    write_project()
    pcb = build()
    if sys.argv[1:] == ["export"]:
        print(write_input(pcb))
        sys.exit()
    if (HERE / "routes.txt").exists():
        finish(pcb, HERE / "routes.txt")
    text = check(pcb)
    placed = {}
    for pad in pcbnew.LoadBoard(str(pcb)).GetPads():
        if pad.GetNetname():
            placed.setdefault(pad.GetNetname(), set()).add((pad.GetParent().GetReference(), pad.GetNumber()))
    print("board matches circuit:", placed == {n: set(p) for n, p in nets().items()})
    print("\n".join(l for l in text.splitlines() if l.startswith("**") or l.startswith("[")))
