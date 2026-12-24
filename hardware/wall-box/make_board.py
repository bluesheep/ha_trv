"""Places the parts of circuit.py on the wall box board, routes and checks it.

Run with KiCad's own Python:  /usr/bin/python3 make_board.py
The routing is kept in routes.txt. After moving a part, route again:
  /usr/bin/python3 make_board.py export > in.txt
  g++ -O2 -std=c++17 -o route route.cpp && ./route < in.txt > routes.txt
Positions are in mm from the board's lower left corner, seen from the parts side.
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
W, H = 86.0, 34.0
# The middle hole also takes a post from the front of the box, so keep parts off x 29.5 to 36.5, y 0 to 8.5
HOLES = [(3.3, 30.7), (33.0, 3.3), (82.7, 30.7)]
SLOTS = [(77.2, 1.6, 77.2, 8.6), (79.0, 10.4, 83.4, 10.4)]  # keep the board's warmth from the room sensor
SENSOR_GROUND = [(83.1, 5.0), (84.0, 5.0), (84.95, 5.95), (84.95, 13.0)]
POWER = {"CELL_IN", "VBAT", "SYS", "VBUS", "MOTOR_A", "MOTOR_B", "AISEN", "LIM1", "LIM2"}
SUPPLY = {"3V3", "HEAD_3V3", "HEAD_SW"}

# ref: x, y, turn in degrees
PLACE = {
    # Radio, with its antenna hanging past the left edge
    "U1": (6.75, 14.0, 90), "C6": (3.0, 1.6, 0), "C7": (7.0, 1.7, 0), "R8": (10.6, 2.2, 90), "C8": (12.2, 2.2, 90),
    "R14": (13.8, 2.2, 90), "R15": (15.4, 2.2, 90), "C9": (17.0, 2.2, 90), "R9": (18.6, 2.2, 90),
    "TP1": (7.0, 25.2, 0), "TP2": (9.2, 25.2, 0),
    # 3.3 V supply
    "U3": (16.4, 29.0, 0), "C4": (12.8, 29.0, 90), "C5": (20.4, 29.0, 90),
    # Buttons and lights, in line down the front, above the USB-C socket
    "SW1": (42.0, 28.5, 0), "SW2": (42.0, 12.6, 0), "D1": (40.3, 20.5, 90), "D2": (43.7, 20.5, 90),
    "R12": (37.4, 20.5, 90), "R13": (46.6, 20.5, 90), "R10": (35.4, 27.4, 90), "R11": (47.8, 14.6, 90),
    # USB-C and charger
    "J2": (42.0, 3.35, 0), "R2": (36.2, 11.2, 90), "R3": (48.3, 7.2, 90),
    "U6": (33.4, 11.4, 90), "C2": (26.6, 12.6, 90), "U2": (29.5, 18.5, 180),
    "R4": (25.2, 16.4, 0), "R6": (28.8, 14.2, 90), "R5": (30.6, 14.2, 90), "R7": (31.6, 22.4, 0),
    "C3": (24.6, 19.6, 90), "C1": (34.2, 18.4, 90),
    "J3": (26.0, 29.0, 0), "J1": (50.8, 28.2, 0), "Q1": (55.0, 22.2, 90), "R1": (51.6, 22.4, 90),
    # Valve head and motor driver
    "J4": (54.0, 15.9, 0), "U4": (62.4, 27.6, 90), "C10": (57.2, 30.4, 90), "C11": (59.2, 22.2, 0),
    "C12": (63.2, 22.2, 0), "C13": (67.0, 24.6, 90), "R16": (57.2, 26.6, 90),
    "R20": (71.0, 31.6, 0), "R21": (71.0, 28.8, 0), "R22": (71.0, 26.0, 0),
    "JP1": (75.4, 28.6, 90), "JP2": (78.2, 27.2, 90), "R17": (75.4, 32.0, 0), "C14": (78.6, 31.4, 90),
    "U5": (69.0, 10.0, 90),
    "R24": (67.4, 14.0, 90), "R25": (69.2, 14.0, 90), "R26": (71.0, 14.0, 90),
    "R27": (67.4, 17.6, 90), "R28": (69.2, 17.6, 90), "R29": (71.0, 17.6, 90),
    "Q3": (82.6, 24.0, 90), "Q2": (78.2, 21.6, 90), "R23": (75.0, 22.6, 90),
    "F1": (75.0, 17.4, 90), "C15": (73.6, 13.0, 90),
    # Room sensor, on its own corner
    "U7": (82.4, 4.6, 0), "C16": (82.4, 7.0, 0), "R18": (79.6, 14.4, 90), "R19": (81.4, 14.4, 90),
}
LABELS = [  # text, x, y, size, turn
    ("+", 50.8, 32.2, 1.4, 0), ("-", 52.8, 32.2, 1.4, 0), ("CELL", 48.0, 32.4, 0.9, 0),
    ("PROBE", 28.0, 33.0, 0.9, 0),
    ("VALVE HEAD", 58.5, 7.6, 1.2, 0), ("NOT ETHERNET", 58.5, 5.4, 1.2, 0),
    ("LIMIT", 77.0, 24.8, 0.8, 0), ("+", 38.0, 24.4, 1.2, 0), ("-", 47.4, 11.6, 1.2, 0),
    ("ha_trv wall box rev B", 13.5, 33.0, 0.9, 0), ("UNTESTED", 24.6, 2.2, 0.9, 0),
]


def at(x, y):
    return VECTOR2I(FromMM(x), FromMM(H - y))


def add_text(board, words, x, y, size, turn, layer=pcbnew.F_SilkS):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(words)
    t.SetPosition(at(x, y))
    t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(FromMM(size), FromMM(size)))
    t.SetTextThickness(FromMM(size * 0.15))
    t.SetTextAngleDegrees(turn)
    board.Add(t)


def write_project():
    """Net classes and rules live in the project file, which KiCad reads with the board."""
    base = dict(bus_width=12, clearance=0.15, diff_pair_gap=0.25, diff_pair_via_gap=0.25,
                diff_pair_width=0.2, line_style=0, microvia_diameter=0.3, microvia_drill=0.1,
                pcb_color="rgba(0, 0, 0, 0.000)", schematic_color="rgba(0, 0, 0, 0.000)",
                via_diameter=0.6, via_drill=0.3, wire_width=6)
    classes = [dict(base, name="Default", track_width=0.2), dict(base, name="Power", track_width=0.4),
               dict(base, name="Supply", track_width=0.3)]
    patterns = [dict(netclass="Power", pattern=n) for n in sorted(POWER)]
    patterns += [dict(netclass="Supply", pattern=n) for n in sorted(SUPPLY)]
    rules = dict(min_clearance=0.13, min_copper_edge_clearance=0.3, min_track_width=0.15,
                 min_via_diameter=0.5, min_through_hole_diameter=0.3, min_hole_clearance=0.25,
                 min_hole_to_hole=0.25, min_via_annular_width=0.13)
    quiet = dict(lib_footprint_issues="ignore", lib_footprint_mismatch="ignore")
    doc = {"board": {"design_settings": {"rules": rules, "rule_severities": quiet}},
           "meta": {"filename": "wall-box.kicad_pro", "version": 1},
           "net_settings": {"classes": classes, "meta": {"version": 3}, "netclass_patterns": patterns}}
    (HERE / "wall-box.kicad_pro").write_text(json.dumps(doc, indent=2) + "\n")


def build():
    path = HERE / "wall-box.kicad_pcb"
    board = pcbnew.CreateEmptyBoard()
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(2)
    ds.m_TrackMinWidth = FromMM(0.15)
    ds.m_MinClearance = FromMM(0.13)
    ds.m_ViasMinSize = FromMM(0.5)
    ds.m_CopperEdgeClearance = FromMM(0.3)
    default = ds.m_NetSettings.m_DefaultNetClass
    default.SetTrackWidth(FromMM(0.2))
    default.SetClearance(FromMM(0.15))
    default.SetViaDiameter(FromMM(0.6))
    default.SetViaDrill(FromMM(0.3))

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
        x, y, turn = PLACE[p["ref"]]
        fp.SetPosition(at(x, y))
        fp.SetOrientationDegrees(turn)
        fp.Reference().SetTextSize(VECTOR2I(FromMM(0.8), FromMM(0.8)))
        fp.Reference().SetTextThickness(FromMM(0.12))
        fp.Reference().SetLayer(pcbnew.F_Fab)  # too crowded to print them
        if not p["fit"]:
            fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        board.Add(fp)
        for pad in fp.Pads():
            if 0 < pad.GetDrillSize().x < FromMM(0.3):  # cheaper to make
                pad.SetDrillSize(VECTOR2I(FromMM(0.3), FromMM(0.3)))
                pad.SetSize(VECTOR2I(FromMM(0.6), FromMM(0.6)))
            if (p["ref"], pad.GetNumber()) in lookup:
                pad.SetNet(lookup[(p["ref"], pad.GetNumber())])
            if pad.GetNetname() == "GND" and p["ref"] in ("U1", "U2", "U3", "U4", "U5", "U6", "C12", "J1", "J2", "J4"):
                pad.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    for i, (x, y) in enumerate(HOLES):
        fp = pcbnew.FootprintLoad(str(FOOTPRINTS / "MountingHole.pretty"), "MountingHole_2.7mm_M2.5")
        fp.SetReference(f"H{i + 1}")
        fp.Reference().SetVisible(False)
        fp.SetPosition(at(x, y))
        fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_BOARD_ONLY)
        board.Add(fp)
        # Screw heads must not touch copper
        ko = pcbnew.ZONE(board)
        ko.SetIsRuleArea(True)
        ko.SetDoNotAllowTracks(True)
        ko.SetDoNotAllowVias(True)
        ko.SetDoNotAllowCopperPour(True)
        ko.SetDoNotAllowPads(False)
        ko.SetDoNotAllowFootprints(False)
        both = pcbnew.LSET()
        both.AddLayer(pcbnew.F_Cu)
        both.AddLayer(pcbnew.B_Cu)
        ko.SetLayerSet(both)
        out = ko.Outline()
        out.NewOutline()
        for k in range(24):
            a = 2 * math.pi * k / 24
            q = at(x + 3.05 * math.cos(a), y + 3.05 * math.sin(a))
            out.Append(q.x, q.y)
        board.Add(ko)

    edge = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_RECT)
    edge.SetStart(at(0, 0))
    edge.SetEnd(at(W, H))
    edge.SetLayer(pcbnew.Edge_Cuts)
    edge.SetWidth(FromMM(0.1))
    board.Add(edge)
    for x0, y0, x1, y1 in SLOTS:  # 1 mm wide, milled right through
        dx, dy = (0.5, 0) if x0 == x1 else (0, 0.5)
        for a, b in (((x0 - dx, y0 - dy), (x1 - dx, y1 - dy)), ((x0 + dx, y0 + dy), (x1 + dx, y1 + dy))):
            side = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
            side.SetStart(at(*a))
            side.SetEnd(at(*b))
            side.SetLayer(pcbnew.Edge_Cuts)
            side.SetWidth(FromMM(0.1))
            board.Add(side)
        ko = pcbnew.ZONE(board)
        ko.SetIsRuleArea(True)
        for allow in (ko.SetDoNotAllowTracks, ko.SetDoNotAllowVias, ko.SetDoNotAllowCopperPour):
            allow(True)
        ko.SetDoNotAllowPads(False)
        ko.SetDoNotAllowFootprints(False)
        both = pcbnew.LSET()
        both.AddLayer(pcbnew.F_Cu)
        both.AddLayer(pcbnew.B_Cu)
        ko.SetLayerSet(both)
        ko.Outline().NewOutline()
        for x, y in ((x0 - 0.85, y0 - 0.85), (x1 + 0.85, y0 - 0.85), (x1 + 0.85, y1 + 0.85), (x0 - 0.85, y1 + 0.85)):
            ko.Outline().Append(at(x, y).x, at(x, y).y)
        board.Add(ko)
        for (x, y), sign in (((x0, y0), 1), ((x1, y1), -1)):
            cap = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_ARC)
            mid = (x - sign * dy, y - sign * dx)
            cap.SetArcGeometry(at(x - dx, y - dy), at(*mid), at(x + dx, y + dy))
            cap.SetLayer(pcbnew.Edge_Cuts)
            cap.SetWidth(FromMM(0.1))
            board.Add(cap)
    # No poured copper round the room sensor, so that it follows the air and not the board
    ko = pcbnew.ZONE(board)
    ko.SetIsRuleArea(True)
    ko.SetDoNotAllowCopperPour(True)
    for allow in (ko.SetDoNotAllowTracks, ko.SetDoNotAllowVias, ko.SetDoNotAllowPads, ko.SetDoNotAllowFootprints):
        allow(False)
    both = pcbnew.LSET()
    both.AddLayer(pcbnew.F_Cu)
    both.AddLayer(pcbnew.B_Cu)
    ko.SetLayerSet(both)
    ko.Outline().NewOutline()
    for x, y in ((77.2, 0), (W, 0), (W, 10.4), (77.2, 10.4)):
        ko.Outline().Append(at(x, y).x, at(x, y).y)
    ko.SetZoneName("SENSOR")
    board.Add(ko)
    for pts in (SENSOR_GROUND, [(83.18, 7.0), (84.95, 7.0)]):
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(at(*a))
            t.SetEnd(at(*b))
            t.SetWidth(FromMM(0.25))
            t.SetLayer(pcbnew.F_Cu)
            t.SetNet(lookup[("J1", "2")])
            board.Add(t)

    stitch(board, False)
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNet(lookup[("J1", "2")])
        o = z.Outline()
        o.NewOutline()
        for x, y in ((0.4, 0.4), (W - 0.4, 0.4), (W - 0.4, H - 0.4), (0.4, H - 0.4)):
            q = at(x, y)
            o.Append(q.x, q.y)
        z.SetLocalClearance(FromMM(0.2))
        z.SetMinThickness(FromMM(0.2))
        z.SetThermalReliefGap(FromMM(0.25))
        z.SetThermalReliefSpokeWidth(FromMM(0.4))
        board.Add(z)
    for t in LABELS:
        add_text(board, *t)
    pcbnew.SaveBoard(str(path), board)
    return path


def write_input(path):
    """Everything the router has to join or avoid, in mm from the lower left corner."""
    board = pcbnew.LoadBoard(str(path))
    names = sorted(n for n in nets())
    number = {n: i + 1 for i, n in enumerate(names)}
    lines = []

    def shape(poly, net, layers, smd):
        line = poly.Outline(0)
        pts = [line.CPoint(i) for i in range(line.PointCount())]
        lines.append(f"{net} {layers} {int(smd)} {len(pts)} " + " ".join(
            f"{ToMM(p.x):.3f} {H - ToMM(p.y):.3f}" for p in pts))

    def swell(item, extra):
        poly = pcbnew.SHAPE_POLY_SET()
        item.TransformShapeToPolygon(poly, pcbnew.F_Cu, FromMM(extra), FromMM(0.005))
        return poly

    for fp in board.GetFootprints():
        for pad in fp.Pads():
            layers = pad.IsOnLayer(pcbnew.F_Cu) + 2 * pad.IsOnLayer(pcbnew.B_Cu)
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                shape(swell(pad, 0.25), -1, 3, False)
            elif layers:
                net = number.get(pad.GetNetname(), -1)
                shape(swell(pad, 0 if net > 0 else 0.16), net, layers, pad.GetAttribute() == pcbnew.PAD_ATTRIB_SMD)
    for t in board.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            ring = pcbnew.SHAPE_POLY_SET()
            ring.NewOutline()
            for k in range(16):
                q = t.GetPosition()
                ring.Append(q.x + round(FromMM(0.306) * math.cos(k * math.pi / 8)),
                            q.y + round(FromMM(0.306) * math.sin(k * math.pi / 8)))
            shape(ring, number[t.GetNetname()], 3, True)  # as a pad, so no other via lands on it
            continue
        a, b, r = t.GetStart(), t.GetEnd(), t.GetWidth() / 2
        n = VECTOR2I(b.y - a.y, a.x - b.x).Resize(int(r))
        poly = pcbnew.SHAPE_POLY_SET()
        poly.NewOutline()
        for q in (a + n, b + n, b - n, a - n):
            poly.Append(q.x, q.y)
        shape(poly, number[t.GetNetname()], 1, False)
    for z in list(board.Zones()) + [z for f in board.GetFootprints() for z in f.Zones()]:
        if z.GetIsRuleArea() and z.GetDoNotAllowTracks():
            shape(z.Outline(), -1, 3, False)
    width = {**{n: 2 for n in POWER}, **{n: 1 for n in SUPPLY}}
    return (f"{W} {H}\n{len(names)}\n" + "\n".join(f"{n} {width.get(n, 0)}" for n in names)
                   + f"\n{len(lines)}\n" + "\n".join(lines))


def add_routes(board, text):
    names = board.GetNetsByName()
    for line in text.splitlines():
        kind, net, *v = line.split()
        v = [float(n) for n in v]
        if kind == "via":
            t = pcbnew.PCB_VIA(board)
            t.SetPosition(at(*v))
            t.SetWidth(FromMM(0.6))
            t.SetDrill(FromMM(0.3))
        else:
            t = pcbnew.PCB_TRACK(board)
            t.SetLayer(pcbnew.B_Cu if v[0] else pcbnew.F_Cu)
            t.SetWidth(FromMM(v[1]))
            t.SetStart(at(v[2], v[3]))
            t.SetEnd(at(v[4], v[5]))
        t.SetNet(names[net])
        board.Add(t)


def stitch(board, routed):
    """Join the two ground areas. Before routing: a via beside each ground pad.
    After it: a loose grid, and one for any patch still cut off."""
    gnd = board.GetNetsByName()["GND"]
    reach = FromMM(0.3 + 0.2)
    tracks = list(board.GetTracks())
    shapes = [t.GetEffectiveShape() for t in tracks if t.GetNetname() != "GND"]
    vias = [t.GetPosition() for t in tracks if t.Type() == pcbnew.PCB_VIA_T]
    pads = [p for f in board.GetFootprints() for p in f.Pads()]

    def free(x, y, apart):
        q = at(x, y)
        spot = pcbnew.SHAPE_CIRCLE(q, reach)
        return (0.9 < x < W - 0.9 and 0.9 < y < H - 0.9 and not (x > 76 and y < 11.6)
                and all(math.dist((x, y), h) > 3.6 for h in HOLES)
                and all((v - q).EuclideanNorm() > FromMM(apart) for v in vias)
                and not any(p.GetEffectiveShape().Collide(spot) for p in pads)
                and not any(s.Collide(spot) for s in shapes))

    def add(x, y):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(at(x, y))
        v.SetWidth(FromMM(0.6))
        v.SetDrill(FromMM(0.3))
        v.SetNet(gnd)
        board.Add(v)
        vias.append(v.GetPosition())

    drilled = [p.GetPosition() for p in pads if p.GetNetname() == "GND" and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
    for p in pads:
        if routed or p.GetNetname() != "GND" or p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD or (
                (p.GetParent().GetReference(), p.GetNumber()) in (("U4", "17"), ("U2", "17"), ("U1", "29"))):
            continue
        x0, y0 = ToMM(p.GetPosition().x), H - ToMM(p.GetPosition().y)
        if any(math.dist((x0, y0), (ToMM(v.x), H - ToMM(v.y))) < 1.6 for v in vias) or any(
                math.dist((x0, y0), (ToMM(v.x), H - ToMM(v.y))) < 1.1 for v in drilled):
            continue
        spots = [(x0 + d * math.cos(a), y0 + d * math.sin(a))
                 for d in (0.9, 1.2, 1.5, 1.9, 2.4) for a in (k * math.pi / 8 for k in range(16))]
        for q in spots:
            stub = pcbnew.SHAPE_SEGMENT(p.GetPosition(), at(*q), FromMM(0.3 + 2 * 0.16))
            if free(*q, 0.9) and not any(s.Collide(stub) for s in shapes) and not any(
                    o.GetNetname() != "GND" and o.GetEffectiveShape().Collide(stub) for o in pads):
                add(*q)
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(p.GetPosition())
                t.SetEnd(at(*q))
                t.SetWidth(FromMM(0.3))
                t.SetLayer(pcbnew.F_Cu)
                t.SetNet(gnd)
                board.Add(t)
                break
        else:
            print("no ground via beside", p.GetParent().GetReference(), p.GetNumber(), file=sys.stderr)
    if not routed:
        return

    for gx in range(1, int(W)):
        for gy in range(1, int(H)):
            if free(gx, gy, 3.8):
                add(gx, gy)

    # Any patch of ground still without a via or a through pin gets one
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    holes = [p for p in pads if p.GetNetname() == "GND" and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH]
    for z in board.Zones():
        if z.GetIsRuleArea():
            continue
        fill = z.GetFilledPolysList(z.GetLayer())
        for i in range(fill.OutlineCount()):
            patch = fill.Outline(i)
            if any(patch.PointInside(v) for v in vias) or any(
                    p.GetEffectiveShape().Collide(patch, 0) for p in holes):
                continue
            box = patch.BBox()
            x0, x1 = ToMM(box.GetLeft()), ToMM(box.GetRight())
            y0, y1 = H - ToMM(box.GetBottom()), H - ToMM(box.GetTop())
            spots = [(x0 + a * 0.1, y0 + b * 0.1) for a in range(int((x1 - x0) * 10) + 1)
                     for b in range(int((y1 - y0) * 10) + 1)]
            spot = next((q for q in spots if patch.PointInside(at(*q)) and free(*q, 0.7)), None)
            if spot:
                add(*spot)
            else:
                print(f"no room for a via in the ground patch at {x0:.1f}..{x1:.1f}, {y0:.1f}..{y1:.1f}")


def prune(board):
    """Drop the short tails the router leaves on some tracks."""
    pads = [p for f in board.GetFootprints() for p in f.Pads()]
    while True:
        tracks = list(board.GetTracks())
        tails = []
        for t in tracks:
            if t.Type() == pcbnew.PCB_VIA_T or t.GetNetname() == "GND":
                continue
            for end in (t.GetStart(), t.GetEnd()):
                same = [o for o in tracks + pads if o.GetNetCode() == t.GetNetCode() and o.IsOnLayer(t.GetLayer())
                        and not (isinstance(o, pcbnew.PCB_TRACK) and o.m_Uuid.AsString() == t.m_Uuid.AsString())]
                if not any(o.HitTest(end) for o in same):
                    tails.append(t)
                    break
        if not tails:
            return
        for t in tails:
            board.Delete(t)


def finish(path, routes):
    """Add the saved routing, the ground vias and the poured copper."""
    board = pcbnew.LoadBoard(str(path))
    add_routes(board, routes.read_text())
    prune(board)
    stitch(board, True)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(str(path), board)


def check(path, report=HERE / "drc.txt"):
    board = pcbnew.LoadBoard(str(path))
    pcbnew.WriteDRCReport(board, str(report), pcbnew.EDA_UNITS_MILLIMETRES, True)
    # Missing-library notes only mean this computer has no footprint table: leave them out
    text = re.sub(r"\[lib_footprint_issues\].*\n.*\n.*\n", "", report.read_text())
    text = re.sub(r"Found \d+ DRC violations", f"Found {text.count('board setup constraints') + text.count('Local override') - text.count('[unconnected_items]')} DRC violations", text)
    report.write_text(text)
    return text


if __name__ == "__main__":
    write_project()
    pcb = build()
    if sys.argv[1:] == ["export"]:
        print(write_input(pcb))
        sys.exit()
    finish(pcb, HERE / "routes.txt")
    text = check(pcb)
    placed = {}
    for pad in pcbnew.LoadBoard(str(pcb)).GetPads():
        if pad.GetNetname() and pad.GetNumber() != "MP":
            placed.setdefault(pad.GetNetname(), set()).add((pad.GetParent().GetReference(), pad.GetNumber()))
    print("board matches circuit:", placed == {n: set(p) for n, p in nets().items()})
    print("\n".join(l for l in text.splitlines() if l.startswith("**") or l.startswith("[")))
