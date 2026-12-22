#!/bin/bash
# Run every input of runs/ with one binary; outputs go to results_<name>/<number of ranks>_ranks/<case>/
# Usage: run_all.sh <cp2k.psmp> <CP2K data directory> <name> <MPI ranks> <parallel runs> [filter]
set -u
export CP2K_BINARY=$1 CP2K_DATA_DIR=$2 RESULTS=$PWD/results_$3/$4_ranks RANKS=$4 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
one_run() {
  folder=$RESULTS/${1#runs/}
  mkdir -p "$folder"
  if [ -e "$folder/run.out" ]; then echo "$folder has an output already"; exit 1; fi
  cp "$1/run.inp" "$folder"; cd "$folder" || exit 1
  nice -n 10 timeout 900 mpirun --bind-to none -n "$RANKS" "$CP2K_BINARY" -i run.inp -o run.out > run.stdout 2>&1
  echo $? > exit_code
  rm -f run.inp
}
export -f one_run
ls -d runs/* | grep -E "${6:-.}" | xargs -P "$5" -I{} bash -c 'one_run {}'
