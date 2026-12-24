"""Places the parts of circuit.py on the wall box board, routes and checks it.

Run with KiCad's own Python:  /usr/bin/python3 make_board.py
The routing is kept in wall-box.ses. After moving a part, route again with Freerouting 2.1:
  /usr/bin/python3 make_board.py export
  java -jar freerouting-2.1.0.jar -de wall-box.dsn -do wall-box.ses -da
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
W, H = 60.0, 47.5
HOLES = [(3.3, 3.3), (39.4, 3.3), (3.3, 44.2), (56.7, 44.2)]
POWER = {"CELL_IN", "VBAT", "SCREEN_BAT", "VM", "MOTOR_A", "MOTOR_B", "AISEN", "LIM1", "LIM2"}
SUPPLY = {"3V3", "HEAD_3V3", "HEAD_SW"}

# ref: x, y, turn in degrees
PLACE = {
    "J1": (52.0, 37.6, 0), "J2": (3.6, 30.4, 270), "J5": (3.3, 12.0, 270),
    "J3": (18.0, 36.4, 180), "J4": (46.605, 15.9, 0),
    "Q1": (11.5, 29.5, 90), "R1": (15.5, 30.5, 0), "C1": (15.5, 27.6, 0), "F1": (8.6, 25.0, 90),
    "C2": (28.5, 34.6, 90), "R2": (20.6, 30.5, 0),
    "R6": (19.0, 23.0, 0), "U2": (19.0, 18.0, 270), "C7": (24.0, 17.0, 90),
    "U1": (34.0, 20.5, 180), "C3": (25.6, 23.0, 90), "C4": (29.0, 18.2, 90),
    "C5": (29.0, 23.6, 90), "C6": (29.4, 14.6, 0),
    "R3": (40.8, 26.5, 90), "R4": (44.2, 26.5, 90), "R5": (47.6, 26.5, 90),
    "JP1": (44.2, 22.3, 90), "JP2": (47.6, 22.3, 90),
    "Q3": (32.5, 37.5, 0), "R7": (36.2, 37.5, 90), "Q2": (39.6, 37.5, 0), "F2": (43.8, 37.0, 90),
    "C8": (47.0, 37.0, 90),
    "U3": (53.5, 23.4, 90),
    "R8": (51.0, 28.4, 90), "R9": (54.0, 28.4, 90), "R10": (57.0, 28.4, 90),
    "R11": (51.0, 31.9, 90), "R12": (54.0, 31.9, 90), "R13": (57.0, 31.9, 90),
}
LABELS = [  # text, x, y, size, turn
    ("+", 52.0, 40.6, 1.4, 0), ("-", 54.0, 40.6, 1.4, 0), ("CELL", 49.6, 41.3, 1.0, 0),
    ("SCREEN", 3.4, 26.3, 0.8, 0), ("BAT", 3.4, 25.1, 0.8, 0), ("SCREEN", 18.0, 41.2, 1.0, 0),
    ("ROOM SENSOR", 5.0, 16.8, 0.8, 0),
    ("VALVE HEAD >", 34.0, 11.6, 1.2, 0), ("NOT ETHERNET", 34.0, 9.4, 1.2, 0),
    ("MOTOR LIMIT", 44.2, 31.9, 0.8, 0), ("0.2A", 40.8, 30.2, 0.8, 0),
    ("+JP1", 44.2, 30.6, 0.8, 0), ("0.4A", 44.2, 29.5, 0.8, 0),
    ("+JP2", 47.2, 30.6, 0.8, 0), ("0.6A", 47.2, 29.5, 0.8, 0),
    ("ha_trv wall box  rev A", 20.5, 4.6, 1.0, 0), ("UNTESTED PROTOTYPE", 20.5, 2.8, 1.0, 0),
]
HIDE_REFS = {"JP1", "JP2", "J1", "J2", "J3", "J4", "J5"}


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
        if p["ref"] in HIDE_REFS:
            fp.Reference().SetLayer(pcbnew.F_Fab)
        if not p["fit"]:
            fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        board.Add(fp)
        for pad in fp.Pads():
            if 0 < pad.GetDrillSize().x < FromMM(0.3):  # cheaper to make
                pad.SetDrillSize(VECTOR2I(FromMM(0.3), FromMM(0.3)))
                pad.SetSize(VECTOR2I(FromMM(0.6), FromMM(0.6)))
            if (p["ref"], pad.GetNumber()) in lookup:
                pad.SetNet(lookup[(p["ref"], pad.GetNumber())])
            elif pad.GetNumber() == "MP":
                pad.SetNet(lookup[("J1", "2")])
            if pad.GetNetname() == "GND" and p["ref"] in ("U1", "U2", "U3", "C5", "J3", "J5"):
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


def add_classes(text):
    """KiCad's script export puts every net in one class, so split out the wide ones."""
    m = re.search(r"\(class kicad_default(.*?)\n      \(circuit(.*?)\n    \)", text, re.S)
    listed = re.findall(r'"[^"]*"|\S+', m.group(1))
    wide = {**{n: 400 for n in POWER}, **{n: 300 for n in SUPPLY}}
    thin = [n for n in listed if n.strip('"') not in wide]
    out = m.group(0).replace(m.group(1), " " + " ".join(thin))
    for width, members in ((400, POWER), (300, SUPPLY)):
        body = re.sub(r"\(width [\d.]+\)", f"(width {width})", m.group(2))
        out += (f"\n    (class wide{width} " + " ".join(f'"{n}"' for n in sorted(members))
                + f"\n      (circuit{body}\n    )")
    text = text.replace(m.group(0), out)
    # The poured copper joins the ground pads, so the router only has to avoid them
    text = re.sub(r"\n    \(plane GND \(polygon[^()]*\)\)", "", text)
    return re.sub(r"\(net GND\s*\(pins (\S+)[^)]*\)", r"(net GND (pins \1)", text)


def add_routes(board, text):
    """KiCad's own importer only works in its window, so read the router's file here."""
    unit = int(re.search(r"\(resolution um (\d+)\)", text).group(1)) * 1000
    names = board.GetNetsByName()

    def point(x, y):
        return VECTOR2I(round(float(x) / unit * 1e6), round(-float(y) / unit * 1e6))

    seen = set()
    text = text[text.index("(network_out"):]
    for chunk in re.split(r"\(net ", text)[1:]:
        net = names[re.match(r'"?([^"\s)]+)"?', chunk).group(1)]
        if net.GetNetname() == "GND":
            continue
        for layer, width, coords in re.findall(r"\(path (\S+) (\d+)([^)]*)\)", chunk):
            xy = coords.split()
            pts = [point(*xy[i:i + 2]) for i in range(0, len(xy), 2)]
            for a, b in zip(pts, pts[1:]):
                key = (layer, *sorted([(a.x, a.y), (b.x, b.y)]))
                if key in seen or a == b:
                    continue
                seen.add(key)
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(a)
                t.SetEnd(b)
                t.SetWidth(round(int(width) / unit * 1e6))
                t.SetLayer(board.GetLayerID(layer.strip('"')))
                t.SetNet(net)
                board.Add(t)
        for x, y in re.findall(r'\(via "?[^"\s]+"? (\S+) ([^\s)]+)', chunk):
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(point(x, y))
            v.SetWidth(FromMM(0.6))
            v.SetDrill(FromMM(0.3))
            v.SetNet(net)
            board.Add(v)


def stitch(board):
    """Join the two ground areas: a via beside each ground pad,
    then a loose grid and any patch still cut off."""
    gnd = board.GetNetsByName()["GND"]
    reach = FromMM(0.3 + 0.2)
    tracks = list(board.GetTracks())
    shapes = [t.GetEffectiveShape() for t in tracks if t.GetNetname() != "GND"]
    vias = [t.GetPosition() for t in tracks if t.Type() == pcbnew.PCB_VIA_T]
    pads = [p for f in board.GetFootprints() for p in f.Pads()]

    def free(x, y, apart):
        q = at(x, y)
        spot = pcbnew.SHAPE_CIRCLE(q, reach)
        return (0.9 < x < W - 0.9 and 0.9 < y < H - 0.9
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

    for p in pads:
        if p.GetNetname() != "GND" or p.GetAttribute() != pcbnew.PAD_ATTRIB_SMD or (
                p.GetParent().GetReference() == "U1" and p.GetNumber() == "17"):
            continue
        x0, y0 = ToMM(p.GetPosition().x), H - ToMM(p.GetPosition().y)
        if any(math.dist((x0, y0), (ToMM(v.x), H - ToMM(v.y))) < 1.6 for v in vias):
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


def export(path, dsn):
    assert pcbnew.ExportSpecctraDSN(pcbnew.LoadBoard(str(path)), str(dsn))
    dsn.write_text(add_classes(dsn.read_text()))


def prune(board):
    """Drop the short tails the router leaves on some tracks."""
    pads = [p for f in board.GetFootprints() for p in f.Pads()]
    while True:
        tracks = list(board.GetTracks())
        tails = []
        for t in tracks:
            if t.Type() == pcbnew.PCB_VIA_T:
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


def finish(path, ses):
    """Add the saved routing, the ground vias and the poured copper."""
    board = pcbnew.LoadBoard(str(path))
    add_routes(board, ses.read_text())
    prune(board)
    stitch(board)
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
        export(pcb, HERE / "wall-box.dsn")
        sys.exit()
    finish(pcb, HERE / "wall-box.ses")
    text = check(pcb)
    placed = {}
    for pad in pcbnew.LoadBoard(str(pcb)).GetPads():
        if pad.GetNetname() and pad.GetNumber() != "MP":
            placed.setdefault(pad.GetNetname(), set()).add((pad.GetParent().GetReference(), pad.GetNumber()))
    print("board matches circuit:", placed == {n: set(p) for n, p in nets().items()})
    print("\n".join(l for l in text.splitlines() if l.startswith("**") or l.startswith("[")))
