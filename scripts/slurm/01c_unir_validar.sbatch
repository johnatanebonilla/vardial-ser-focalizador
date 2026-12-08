#!/bin/bash
# E1c/E1d. Une la extracción por país (hisp y col) y valida el filtro frente a spaCy 2024.
# Uso:  sbatch slurm/01c_unir_validar.sbatch
#SBATCH --job-name=vh_unir
#SBATCH --partition=longrun
#SBATCH --cpus-per-task=8
#SBATCH --mem=128G
#SBATCH --time=02:00:00
#SBATCH --output=/path/to/vardial_hisp/logs/unir_%j.log
source /path/to/vardial_hisp/env.sh
set -e
$PY $VH/scripts/01c_unir.py --fuente hisp
$PY $VH/scripts/01c_unir.py --fuente col
$PY $VH/scripts/01d_validar.py
