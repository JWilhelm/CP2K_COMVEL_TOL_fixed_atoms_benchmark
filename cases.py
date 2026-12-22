"""Test set, fixed before the first run. Every case is run with 1, 2 and 4 MPI ranks and with both builds.

name: (system, ensemble, groups of fixed atoms [(first atom, last atom, COMPONENTS_TO_FIX), ...], further options)
Options: comvel = value of COMVEL_TOL, angvel = value of ANGVEL_TOL, restraint = force constant of FIXED_ATOMS&RESTRAINT.
"""
FIXED_LAYER, SHEET = [(1, 25, "XYZ")], [(1, 32, "XYZ")]
CASES = {
    # 125 argon atoms, periodic; atoms 1 to 25 are one layer
    "argon_nve": ("argon", "NVE", FIXED_LAYER, {"comvel": 0.0}),
    "argon_nve_tolerance_1E-6": ("argon", "NVE", FIXED_LAYER, {"comvel": 1.0E-6}),
    "argon_nvt": ("argon", "NVT", FIXED_LAYER, {"comvel": 0.0}),
    "argon_langevin": ("argon", "LANGEVIN", FIXED_LAYER, {"comvel": 0.0}),
    "argon_npt_i": ("argon", "NPT_I", FIXED_LAYER, {"comvel": 0.0}),
    "argon_nve_fixed_x": ("argon", "NVE", [(1, 25, "X")], {"comvel": 0.0}),
    "argon_nve_fixed_y": ("argon", "NVE", [(1, 25, "Y")], {"comvel": 0.0}),
    "argon_nve_fixed_z": ("argon", "NVE", [(1, 25, "Z")], {"comvel": 0.0}),
    "argon_nve_fixed_xy": ("argon", "NVE", [(1, 25, "XY")], {"comvel": 0.0}),
    "argon_nve_fixed_xz": ("argon", "NVE", [(1, 25, "XZ")], {"comvel": 0.0}),
    "argon_nve_fixed_yz": ("argon", "NVE", [(1, 25, "YZ")], {"comvel": 0.0}),
    "argon_nve_mixed": ("argon", "NVE", [(1, 25, "XYZ"), (26, 50, "Z"), (51, 60, "XY")], {"comvel": 0.0}),
    "argon_nve_z_of_all_atoms": ("argon", "NVE", [(1, 125, "Z")], {"comvel": 0.0}),
    "argon_nve_one_free_atom": ("argon", "NVE", [(1, 124, "XYZ")], {"comvel": 0.0}),
    # 24 water molecules on a graphene sheet (atoms 1 to 32), the system of the report
    "water_on_carbon_nve": ("water_on_carbon", "NVE", SHEET, {"comvel": 0.0}),
    "water_on_carbon_nvt": ("water_on_carbon", "NVT", SHEET, {"comvel": 0.0}),
    "water_on_carbon_nvt_fixed_z": ("water_on_carbon", "NVT", [(1, 32, "Z")], {"comvel": 0.0}),
    # UO2 with the core-shell model, 96 atoms
    "UO2_core_shell_nve": ("UO2", "NVE", [(1, 24, "XYZ")], {"comvel": 0.0}),
    "UO2_core_shell_nvt": ("UO2", "NVT", [(1, 24, "XYZ")], {"comvel": 0.0}),
    "UO2_core_shell_nve_mixed": ("UO2", "NVE", [(1, 12, "XYZ"), (13, 40, "Z"), (41, 60, "XY")], {"comvel": 0.0}),
    # argon cluster, not periodic
    "cluster_nve": ("cluster", "NVE", [(1, 3, "XYZ")], {"comvel": 0.0}),
    "cluster_nve_angular": ("cluster", "NVE", [(1, 3, "XYZ")], {"angvel": 0.0}),
    "cluster_nve_both": ("cluster", "NVE", [(1, 3, "XYZ")], {"comvel": 0.0, "angvel": 0.0}),
    "cluster_nve_both_fixed_z": ("cluster", "NVE", [(1, 5, "Z")], {"comvel": 0.0, "angvel": 0.0}),
    # controls: fixed atoms without COMVEL_TOL, atoms held by a restraint, no fixed atoms
    "control_argon_nve_without_comvel_tol": ("argon", "NVE", FIXED_LAYER, {}),
    "control_argon_npt_i_without_comvel_tol": ("argon", "NPT_I", FIXED_LAYER, {}),
    "control_water_on_carbon_nvt_without_comvel_tol": ("water_on_carbon", "NVT", SHEET, {}),
    "control_UO2_core_shell_nve_without_comvel_tol": ("UO2", "NVE", [(1, 24, "XYZ")], {}),
    "control_argon_nve_restraint": ("argon", "NVE", FIXED_LAYER, {"comvel": 0.0, "restraint": 0.01}),
    "control_argon_nve_nothing_fixed": ("argon", "NVE", [], {"comvel": 0.0}),
    "control_argon_nvt_nothing_fixed": ("argon", "NVT", [], {"comvel": 0.0}),
    "control_argon_langevin_nothing_fixed": ("argon", "LANGEVIN", [], {"comvel": 0.0}),
    "control_argon_npt_i_nothing_fixed": ("argon", "NPT_I", [], {"comvel": 0.0}),
    "control_water_on_carbon_nvt_nothing_fixed": ("water_on_carbon", "NVT", [], {"comvel": 0.0}),
    "control_UO2_core_shell_nve_nothing_fixed": ("UO2", "NVE", [], {"comvel": 0.0}),
    "control_cluster_nve_both_nothing_fixed": ("cluster", "NVE", [], {"comvel": 0.0, "angvel": 0.0}),
}
STEPS = 500
