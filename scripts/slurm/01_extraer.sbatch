#!/bin/bash
# E1a. Regex + enrutado (CPU), una unidad (~1 M tweets) por tarea del array.
# Uso:  sbatch --array=0-250%100 slurm/01_extraer.sbatch hisp   (col: --array=0-35)
#SBATCH --job-name=vh_extraer
#SBATCH --partition=longrun
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --output=/path/to/vardial_hisp/logs/extraer_%A_%a.log
source /path/to/vardial_hisp/env.sh
$PY $VH/scripts/01_extraer.py --fuente ${1:-hisp} --unidad $SLURM_ARRAY_TASK_ID
