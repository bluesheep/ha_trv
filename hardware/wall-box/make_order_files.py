"""Writes order/: a zip for a board maker, a sheet to etch from, and the parts list.

Run with /usr/bin/python3.
"""
import csv
import shutil
import subprocess
from pathlib import Path

from circuit import PARTS

HERE = Path(__file__).parent
PCB = HERE / "wall-box.kicad_pcb"
OUT = HERE / "order"


def run(*args):
    subprocess.run(["kicad-cli", "pcb", "export", *args, str(PCB)], check=True, capture_output=True)


def main():
    gerbers = OUT / "gerbers"
    shutil.rmtree(OUT, ignore_errors=True)
    gerbers.mkdir(parents=True)
    run("gerbers", "-l", "F.Cu,B.Cu,F.SilkS,F.Mask,B.Mask,Edge.Cuts", "--subtract-soldermask", "-o", str(gerbers))
    run("drill", "--excellon-separate-th", "-o", str(gerbers) + "/")
    shutil.make_archive(str(OUT / "wall-box-gerbers"), "zip", gerbers)
    shutil.rmtree(gerbers)

    # Real size. The back is seen through the board, as toner transfer needs. The links sheet is for the parts side
    run("pdf", "-l", "B.Cu,Edge.Cuts", "--black-and-white", "-o", str(OUT / "etch-back.pdf"))
    run("pdf", "-l", "F.Cu,F.SilkS,Edge.Cuts", "--black-and-white", "-o", str(OUT / "wire-links.pdf"))

    groups = {}
    for p in PARTS:
        groups.setdefault((p["value"], p["footprint"], p["desc"]), []).append(p["ref"])
    with open(OUT / "parts.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Part", "Where", "How many", "What to buy"])
        for (value, _, desc), refs in groups.items():
            w.writerow([value, " ".join(sorted(refs, key=lambda r: (r[0], int("".join(c for c in r if c.isdigit()))))), len(refs), desc])


if __name__ == "__main__":
    main()
