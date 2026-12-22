#!/usr/bin/env python3
"""Write runs/<case>/run.inp for all cases of cases.py."""
import math
import pathlib
from cases import CASES, STEPS


def argon():
    return [("Ar", 4.2*k + 0.02*math.sin(7*i + 3*j + k), 4.2*j + 0.02*math.sin(5*i + j + 2*k), 4.2*i + 0.02*math.sin(i + 11*j + 5*k))
            for i in range(5) for j in range(5) for k in range(5)], (21.0, 21.0, 21.0), True


def cluster():
    golden = (1 + math.sqrt(5))/2
    corners = [(0, a, b*golden) for a in (1, -1) for b in (1, -1)]
    corners += [(y, z, x) for x, y, z in corners] + [(z, x, y) for x, y, z in corners]
    return [("Ar", 0.0, 0.0, 0.0)] + [("Ar", *(1.9*c for c in p)) for p in corners], (40.0, 40.0, 40.0), False


def water_on_carbon():
    a, b = 1.42*math.sqrt(3), 1.42*3
    sheet = [("C", (i + x)*a, (j + y)*b, 0.0) for i in range(4) for j in range(2)
             for x, y in ((0.0, 0.0), (0.0, 1/3), (0.5, 0.5), (0.5, 5/6))]
    water = []
    for k in range(4):
        for j in range(2):
            for i in range(3):
                x, y, z, t = (i + 0.5*(k % 2))*4*a/3, (j + 0.3)*b, 3.4 + 3.1*k, 0.9*i + 2.1*j + 1.3*k
                u, v = (math.cos(t), math.sin(t), 0.0), (-0.6*math.sin(t), 0.6*math.cos(t), 0.8)
                water.append(("O", x, y, z))
                for s in (1, -1):
                    c, d = 1.012*math.cos(math.radians(113.24/2)), s*1.012*math.sin(math.radians(113.24/2))
                    water.append(("H", *(p + c*q + d*r for p, q, r in zip((x, y, z), u, v))))
    return sheet + water, (4*a, 2*b, 16.0), True


def uo2():
    lines = pathlib.Path("uo2_displ.xyz").read_text().splitlines()[2:98]
    return [(l.split()[0], *map(float, l.split()[1:4])) for l in lines], (10.936, 10.936, 10.936), True


def lennard_jones(pairs):
    return "".join(f"""        &LENNARD-JONES
          ATOMS {a} {b}
          EPSILON [K_e] {eps}
          SIGMA [angstrom] {sigma}
          RCUT [angstrom] {rcut}
        &END LENNARD-JONES
""" for a, b, eps, sigma, rcut in pairs)


def charges(values):
    return "".join(f"      &CHARGE\n        ATOM {k}\n        CHARGE {q}\n      &END CHARGE\n" for k, q in values.items())


NO_EWALD = "      &EWALD\n        EWALD_TYPE NONE\n      &END EWALD\n"
SPME = "      &EWALD\n        EWALD_TYPE SPME\n        ALPHA 0.44\n        GMAX 32\n      &END EWALD\n"
UO2_FORCE_FIELD = charges({"U": 4.0, "O": -2.0}) + """      &NONBONDED
        &BUCK4RANGES
          A [eV] 20908.03
          ATOMS O O
          B [angstrom^-1] 7.71604938272
          C [eV*angstrom^6] 229.04
          POLY1 [eV] 4204.472427467161 -7959.112702279119 6021.074988330987 -2270.766871550818 426.319753380798 -31.850801875744
          POLY2 [eV] 6.734634669569 -6.692698089020 1.656245757939 -0.122636741736
          R1 1.17
          R2 1.62
          R3 2.84
          RCUT 10.4
        &END BUCK4RANGES
        &WILLIAMS
          A [eV] 844.41
          ATOMS U O
          B [angstrom^-1] 2.35159661652
          C [eV*angstrom^6] 0.0
          RCUT 10.4
        &END WILLIAMS
        &WILLIAMS
          A [eV] 0.0
          ATOMS U U
          B [angstrom^-1] 0.0
          C [eV*angstrom^6] 0.0
          RCUT 10.4
        &END WILLIAMS
      &END NONBONDED
      &SHELL U
        CORE_CHARGE -2.840000
        MASS_FRACTION 0.1
        SHELL_CHARGE 6.840000
        SPRING [eV*angstrom^-2] 171.556
      &END SHELL
      &SHELL O
        CORE_CHARGE 1.186267
        MASS_FRACTION 0.2
        SHELL_CHARGE -3.186267
        SPRING [eV*angstrom^-2] 70.824
      &END SHELL
"""
WATER_FORCE_FIELD = """      &BOND
        ATOMS O H
        K [kcalmol*angstrom^-2] 529.581
        R0 [angstrom] 1.012
      &END BOND
      &BEND
        ATOMS H O H
        K [kcalmol*rad^-2] 37.95
        THETA0 [deg] 113.24
      &END BEND
      &BOND
        ATOMS C C
        K [kcalmol*angstrom^-2] 469.0
        R0 [angstrom] 1.42
      &END BOND
      &BEND
        ATOMS C C C
        K [kcalmol*rad^-2] 63.0
        THETA0 [deg] 120.0
      &END BEND
""" + charges({"C": 0.0, "O": -0.82, "H": 0.41}) + "      &NONBONDED\n" + lennard_jones(
    [("O", "O", 78.2, 3.165, 7.0), ("C", "O", 47.2, 3.19, 7.0), ("C", "C", 0.0, 3.4, 7.0), ("O", "H", 0.0, 3.0, 7.0),
     ("H", "H", 0.0, 3.0, 7.0), ("C", "H", 0.0, 3.0, 7.0)]) + "      &END NONBONDED\n"
ARGON_FORCE_FIELD = charges({"Ar": 0.0}) + "      &NONBONDED\n" + lennard_jones([("Ar", "Ar", 119.8, 3.405, 8.0)]) + "      &END NONBONDED\n"
SYSTEMS = {  # positions, force field, electrostatics, temperature (K), time step (fs), connectivity
    "argon": (argon, ARGON_FORCE_FIELD, NO_EWALD, 150, 2.0, "      CONNECTIVITY OFF\n"),
    "cluster": (cluster, ARGON_FORCE_FIELD, NO_EWALD, 15, 2.0, "      CONNECTIVITY OFF\n"),
    "water_on_carbon": (water_on_carbon, WATER_FORCE_FIELD, SPME, 300, 0.5, "      &GENERATE\n        CREATE_MOLECULES\n      &END GENERATE\n"),
    "UO2": (uo2, UO2_FORCE_FIELD, SPME, 300, 0.5, "      CONNECTIVITY OFF\n"),
}
THERMOSTAT = """    &THERMOSTAT
      TYPE CSVR
      &CSVR
        TIMECON 100
      &END CSVR
    &END THERMOSTAT
"""
ENSEMBLES = {
    "NVE": "", "NVT": THERMOSTAT, "LANGEVIN": "    &LANGEVIN\n      GAMMA 0.001\n    &END LANGEVIN\n",
    "NPT_I": THERMOSTAT + "    &BAROSTAT\n      PRESSURE 1.0\n      TIMECON 500\n    &END BAROSTAT\n",
}


def write(name):
    system, ensemble, fixed, options = CASES[name]
    positions, force_field, ewald, temperature, time_step, connectivity = SYSTEMS[system]
    atoms, cell, periodic = positions()
    restraint = f"      &RESTRAINT\n        K {options['restraint']}\n      &END RESTRAINT\n" if "restraint" in options else ""
    constraint = "  &CONSTRAINT\n" + "".join(
        f"    &FIXED_ATOMS\n      COMPONENTS_TO_FIX {c}\n      LIST {a}..{b}\n{restraint}    &END FIXED_ATOMS\n" for a, b, c in fixed) + "  &END CONSTRAINT\n"
    tolerances = "".join(f"    {k.upper()}_TOL {options[k]}\n" for k in ("comvel", "angvel") if k in options)
    keys = ["TRAJECTORY", "VELOCITIES"] + (["CORE_TRAJECTORY", "SHELL_TRAJECTORY"] if system == "UO2" else []) + (["CELL"] if ensemble == "NPT_I" else [])
    printing = "".join(f"    &{k}\n      &EACH\n        MD {STEPS//10}\n      &END EACH\n    &END {k}\n" for k in keys)
    folder = pathlib.Path("runs")/name
    folder.mkdir(parents=True, exist_ok=True)
    (folder/"run.inp").write_text(f"""&GLOBAL
  PROJECT run
  RUN_TYPE MD
  PRINT_LEVEL LOW
&END GLOBAL
&MOTION
{constraint if fixed else ""}  &MD
    ENSEMBLE {ensemble}
    STEPS {STEPS}
    TIMESTEP {time_step}
    TEMPERATURE {temperature}
{tolerances}{ENSEMBLES[ensemble]}    &PRINT
      &PROGRAM_RUN_INFO
        &EACH
          MD {STEPS//10}
        &END EACH
      &END PROGRAM_RUN_INFO
    &END PRINT
  &END MD
  &PRINT
{printing}    &RESTART OFF
    &END RESTART
    &RESTART_HISTORY OFF
    &END RESTART_HISTORY
  &END PRINT
&END MOTION
&FORCE_EVAL
  METHOD FIST
  STRESS_TENSOR ANALYTICAL
  &MM
    &FORCEFIELD
{force_field}    &END FORCEFIELD
    &POISSON
{"" if periodic else "      PERIODIC NONE" + chr(10)}{ewald}    &END POISSON
  &END MM
  &SUBSYS
    &CELL
      ABC {cell[0]:.6f} {cell[1]:.6f} {cell[2]:.6f}
{"" if periodic else "      PERIODIC NONE" + chr(10)}    &END CELL
    &COORD
{"".join(f"      {n:2s} {x:14.8f} {y:14.8f} {z:14.8f}" + chr(10) for n, x, y, z in atoms)}    &END COORD
    &TOPOLOGY
{connectivity}    &END TOPOLOGY
  &END SUBSYS
&END FORCE_EVAL
""")


if __name__ == "__main__":
    for name in CASES:
        write(name)
    print(len(CASES), "inputs")
