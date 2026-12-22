# CP2K: COMVEL_TOL moves the atoms of FIXED_ATOMS

With `COMVEL_TOL` in `MOTION/MD`, CP2K subtracts the velocity of the centre of mass from the velocities of the atoms when it is larger than the given value. The current CP2K master subtracts it from all atoms, also from those of `FIXED_ATOMS`: the fixed atoms move. The pull request changes only the free components, by the amount that makes the total momentum of the free components zero, separately for x, y and z.

Reported in the CP2K Google Group: https://lists.cp2k.org/archives/cp2k-user/2024-June/020300.html (water and a fixed carbon structure drift in opposite directions).

## Test set

The 36 cases in `cases.py` were fixed before the first run. Each one is run for 500 steps with 1, 2 and 4 MPI ranks and with both builds (216 runs).

- 24 cases with fixed atoms and `COMVEL_TOL` and/or `ANGVEL_TOL`: argon (NVE, NVT, Langevin, NPT_I; every choice of `COMPONENTS_TO_FIX`), water on a graphene sheet, UO2 with the core-shell model, an argon cluster that is not periodic.
- 12 controls that the pull request must not change: fixed atoms without `COMVEL_TOL`, atoms held by a restraint, nothing fixed.

## When a run counts as right

- Cases with fixed atoms: no fixed component of an atom, its core or its shell moves by more than 1E-7 Å (NPT_I: fractional position), and with `COMVEL_TOL 0` the velocity of the centre of mass of the free components is below 1E-9 atomic units at every printed step after the start.
- Controls: energies, positions and velocities are identical to the last printed digit in both builds, and no fixed atom moves.

One change was made after the runs: the evaluation first included the velocities of step 0. CP2K prints them before `COMVEL_TOL` acts for the first time (after step 1), and they are the same in both builds. With partly fixed atoms the free components have a total momentum there (up to 9E-6 atomic units), so 27 runs of the pull request counted as wrong. Step 0 is now left out for both builds; the count of the current CP2K master is 6 of 72 either way.

## Result

| | current CP2K master | pull request |
|---|---|---|
| cases with fixed atoms | right in 6 of 72 runs | right in 72 of 72 runs |
| controls | reference | identical in 36 of 36 runs |

The 6 runs that are right with the current CP2K master are the case with only `ANGVEL_TOL` (it leaves fixed atoms in place) and the case with z fixed for all atoms. All runs are in [table_all_cases.md](table_all_cases.md).

The system of the report was also run for 20 ps with and without `COMVEL_TOL` (`runs_report/`), displacement of the centre of mass of the graphene sheet and of the water (x, y, z in Å) in `table_report.txt`.

## Files

- `cases.py`, `make_inputs.py`: test set and inputs (`runs/`); `uo2_displ.xyz` is from the CP2K regtests
- `make_report_inputs.py`, `run_report.sh`, `evaluate_report.py`: the 20 ps runs
- `run_all.sh`: runs all inputs with one build; `make_table.py`: evaluation
- `change_of_md_vel_utils.diff`: the source change of the build `pull_request`. All outputs print the same source revision, because this build was compiled before the change was committed
- `neutral_paths.py`: replaces user and project names in the outputs
- `results_current_master/`, `results_pull_request/`, `results_report_*/`: outputs
