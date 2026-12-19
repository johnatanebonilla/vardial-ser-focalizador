#!/bin/bash
#SBATCH --cpus-per-task=2
#SBATCH --mem=64G
#SBATCH --time=00:45:00
set -e
source env.sh
"$PY" rates.py "$1"
