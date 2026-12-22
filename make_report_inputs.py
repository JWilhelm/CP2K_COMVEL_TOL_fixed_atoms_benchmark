#!/usr/bin/env python3
"""The system of the report for 20 ps: runs_report/<case>/run.inp, with and without COMVEL_TOL.
evaluate_report.py prints how far the graphene sheet and the water have moved."""
import pathlib

for case, name in {"with_comvel_tol": "water_on_carbon_nvt", "without_comvel_tol": "control_water_on_carbon_nvt_without_comvel_tol"}.items():
    text = (pathlib.Path("runs")/name/"run.inp").read_text()
    folder = pathlib.Path("runs_report")/case
    folder.mkdir(parents=True, exist_ok=True)
    (folder/"run.inp").write_text(text.replace("STEPS 500\n", "STEPS 40000\n").replace("MD 50\n", "MD 4000\n"))
