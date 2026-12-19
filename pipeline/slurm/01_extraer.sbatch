#!/bin/bash
#SBATCH --job-name=vh_extraer
#SBATCH --partition=longrun
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --output=/path/to/vardial_hisp/logs/extraer_%A_%a.log
source /path/to/vardial_hisp/env.sh
$PY $VH/scripts/01_extraer.py --fuente ${1:-hisp} --unidad $SLURM_ARRAY_TASK_ID
