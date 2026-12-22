#!/usr/bin/env python3
"""Read all outputs, write table_all_cases.md and print the counts.  Usage: make_table.py <results name> <results name>

Fixed atoms: right if no fixed component of an atom (and of its core and its shell) moves, i.e. the positions printed ten times
during the run are those of the input within POSITION_TOLERANCE (NPT_I: the fractional positions), and, with COMVEL_TOL 0,
the total momentum of the free components is zero within MOMENTUM_TOLERANCE at every printed step after the start. The velocities
of step 0 are left out: CP2K prints them before COMVEL_TOL acts for the first time (after step 1).
Nothing fixed, restraint, or no COMVEL_TOL: right if all energies, positions and velocities are identical, to the last digit,
in both builds.
"""
import pathlib
import re
import sys
from cases import CASES
from make_inputs import SYSTEMS

POSITION_TOLERANCE = 1.0E-7  # Angstrom
MOMENTUM_TOLERANCE = 1.0E-9  # atomic units of velocity: momentum of the free components divided by their mass
MASS = {"Ar": 39.948, "C": 12.0107, "O": 15.9994, "H": 1.00794, "U": 238.02891}
RANKS = [1, 2, 4]


def frames(path):
    lines = path.read_text().splitlines()
    n = int(lines[0])
    return [[l.split() for l in lines[i + 2:i + 2 + n]] for i in range(0, len(lines), n + 2)]


def fixed_components(name):
    system, _, groups, options = CASES[name]
    fixed = [[False]*3 for _ in SYSTEMS[system][0]()[0]]
    for a, b, components in groups if "restraint" not in options else []:
        for i in range(a - 1, b):
            for c in components:
                fixed[i]["XYZ".index(c)] = True
    return fixed


def evaluate(folder, name):
    """Number of fixed atoms that moved, largest displacement of a fixed component, largest velocity of the free components."""
    if not (folder/"exit_code").exists() or (folder/"exit_code").read_text().strip() != "0":
        return None
    fixed, moved, largest = fixed_components(name), set(), 0.0
    lengths = [[1.0]*3]*11
    if CASES[name][1] == "NPT_I":
        lengths = [[float(l.split()[k]) for k in (2, 6, 10)] for l in (folder/"run-1.cell").read_text().splitlines() if not l.startswith("#")]
    for kind in ("pos", "copos", "shpos"):
        if not (folder/f"run-{kind}-1.xyz").exists():
            continue
        steps = frames(folder/f"run-{kind}-1.xyz")
        assert len(steps) == 11
        for step, length in zip(steps, lengths):
            for i, (atom, start) in enumerate(zip(step, steps[0])):
                for c in range(3):
                    d = abs(float(atom[c + 1])/length[c] - float(start[c + 1])/lengths[0][c])*lengths[0][c]
                    if fixed[i][c]:
                        largest = max(largest, d)
                        if d > POSITION_TOLERANCE:
                            moved.add(i)
    velocity = 0.0
    for step in frames(folder/"run-vel-1.xyz")[1:]:
        for c in range(3):
            free = [(MASS[a[0]], float(a[c + 1])) for a, f in zip(step, fixed) if not f[c]]
            if free:
                velocity = max(velocity, abs(sum(m*v for m, v in free)/sum(m for m, _ in free)))
    return len(moved), largest, velocity


def printed_numbers(folder):
    energies = "\n".join(" ".join(l.split()[:6]) for l in (folder/"run-1.ener").read_text().splitlines()[1:])
    return [energies] + [p.read_text() for p in sorted(folder.glob("run-*-1.xyz"))]


def first_steps(folder):
    return [float(l.split()[4]) for l in (folder/"run-1.ener").read_text().splitlines()[1:22]]


def main():
    names = sys.argv[1:]
    counts, rows, rank_differences = {}, [], {n: 0.0 for n in names}
    for name, (_, _, groups, options) in CASES.items():
        control = name.startswith("control_")
        n_fixed = sum(any(f) for f in fixed_components(name))
        for ranks in RANKS:
            folders = {n: pathlib.Path(f"results_{n}")/f"{ranks}_ranks"/name for n in names}
            cells = []
            for n in names:
                result = evaluate(folders[n], name)
                key = ("control" if control else "test", n)
                right, total = counts.get(key, (0, 0))
                if result is None:
                    cells.append("run failed | | | WRONG")
                    counts[key] = (right, total + 1)
                    continue
                moved, largest, velocity = result
                if control:
                    ok = printed_numbers(folders[n]) == printed_numbers(folders[names[0]]) and moved == 0
                else:
                    ok = moved == 0 and (velocity < MOMENTUM_TOLERANCE or options.get("comvel", 1) > 0)
                counts[key] = (right + ok, total + 1)
                cells.append(f"{moved} of {n_fixed} | {largest:.4f} | {velocity:.1e} | {'right' if ok else 'WRONG'}")
                rank_differences[n] = max([rank_differences[n]] + [abs(a - b) for a, b in zip(first_steps(folders[n]), first_steps(
                    pathlib.Path(f"results_{n}")/"1_ranks"/name))])
            rows.append(f"| {name} | {ranks} | " + " | ".join(cells) + " |")
    table = ["# All test cases", "", "For each build: fixed atoms that moved, largest displacement of a fixed component (Å), largest velocity of the centre of mass "
             "of the free components (atomic units).", "", "| test case | MPI ranks |" + "".join(f" moved, {n} | displacement | velocity | |" for n in names),
             "|" + "---|"*(2 + 4*len(names))] + rows
    pathlib.Path("table_all_cases.md").write_text("\n".join(table) + "\n")
    for (kind, n), (right, total) in counts.items():
        print(f"{kind} cases, {n}: right in {right} of {total} runs")
    print("largest difference of the potential energy between 1, 2 and 4 MPI ranks in the first 20 steps (hartree):", rank_differences)


if __name__ == "__main__":
    main()
