#!/usr/bin/env python3
"""Displacement (Å) of the centre of mass of the graphene sheet and of the water between the start and the end of the 20 ps run."""
import pathlib
from make_table import MASS, frames

for folder in sorted(pathlib.Path(".").glob("results_report_*/*")):
    steps = frames(folder/"run-pos-1.xyz")
    line = []
    for elements in ("C", "OH"):
        atoms = [i for i, a in enumerate(steps[0]) if a[0] in elements]
        mass = sum(MASS[steps[0][i][0]] for i in atoms)
        line.append([sum(MASS[steps[0][i][0]]*(float(steps[-1][i][c]) - float(steps[0][i][c])) for i in atoms)/mass for c in (1, 2, 3)])
    print(f"{str(folder):55s} graphene {line[0][0]:8.3f} {line[0][1]:8.3f} {line[0][2]:8.3f}   water {line[1][0]:8.3f} {line[1][1]:8.3f} {line[1][2]:8.3f}")
