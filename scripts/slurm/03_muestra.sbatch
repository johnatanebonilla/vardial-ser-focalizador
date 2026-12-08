#!/bin/bash
# E3. Muestra estratificada por país para anotar (CPU).
# Uso:  sbatch slurm/03_muestra.sbatch
#SBATCH --job-name=vh_muestra
#SBATCH --partition=longrun
#SBATCH --cpus-per-task=4
#SBATCH --mem=128G
#SBATCH --time=02:00:00
#SBATCH --output=/path/to/vardial_hisp/logs/muestra_%j.log
source /path/to/vardial_hisp/env.sh
$PY $VH/scripts/03_muestra.py
