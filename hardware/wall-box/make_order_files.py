"""Writes the files JLCPCB asks for into order/. Run with /usr/bin/python3."""
import csv
import shutil
import subprocess
from pathlib import Path

import pcbnew
from pcbnew import ToMM

from circuit import PARTS

HERE = Path(__file__).parent
PCB = HERE / "wall-box.kicad_pcb"
OUT = HERE / "order"


def main():
    gerbers = OUT / "gerbers"
    shutil.rmtree(OUT, ignore_errors=True)
    gerbers.mkdir(parents=True)
    layers = "F.Cu,B.Cu,F.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts"
    subprocess.run(["kicad-cli", "pcb", "export", "gerbers", "-l", layers, "--subtract-soldermask",
                    "-o", str(gerbers), str(PCB)], check=True, capture_output=True)
    subprocess.run(["kicad-cli", "pcb", "export", "drill", "--excellon-separate-th",
                    "-o", str(gerbers) + "/", str(PCB)], check=True, capture_output=True)
    shutil.make_archive(str(OUT / "wall-box-gerbers"), "zip", gerbers)
    shutil.rmtree(gerbers)

    groups = {}
    for p in PARTS:
        if p["fit"]:
            groups.setdefault((p["value"], p["footprint"], p["lcsc"], p["desc"]), []).append(p["ref"])
    with open(OUT / "bom.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "Description"])
        for (value, fp, lcsc, desc), refs in groups.items():
            w.writerow([value, ",".join(refs), fp.split(":")[1], lcsc, desc])

    board = pcbnew.LoadBoard(str(PCB))
    fitted = {p["ref"] for p in PARTS if p["fit"]}
    with open(OUT / "placement.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for fp in sorted(board.GetFootprints(), key=lambda f: f.GetReference()):
            if fp.GetReference() not in fitted:
                continue
            pads = [p.GetBoundingBox() for p in fp.Pads()]  # middle of the pads
            x = (min(b.GetLeft() for b in pads) + max(b.GetRight() for b in pads)) / 2
            y = (min(b.GetTop() for b in pads) + max(b.GetBottom() for b in pads)) / 2
            w.writerow([fp.GetReference(), f"{ToMM(int(x)):.3f}mm", f"{-ToMM(int(y)):.3f}mm", "Top",
                        f"{fp.GetOrientationDegrees() % 360:.0f}"])


if __name__ == "__main__":
    main()
