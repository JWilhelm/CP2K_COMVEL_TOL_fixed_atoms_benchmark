#!/bin/bash
# Run the 20 ps runs of runs_report/ with one binary. Usage: run_report.sh <cp2k.psmp> <CP2K data directory> <name>
set -u
export CP2K_DATA_DIR=$2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for case in runs_report/*; do
  folder=results_report_$3/$(basename "$case"); mkdir -p "$folder"; cp "$case/run.inp" "$folder"
  (cd "$folder" && nice -n 10 mpirun --bind-to none -n 1 "$1" -i run.inp -o run.out > run.stdout 2>&1; echo $? > exit_code; rm -f run.inp)
done
