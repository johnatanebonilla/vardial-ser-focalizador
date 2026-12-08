#!/bin/bash
# E6. Entrena hisp-model: robertuito/beto × 3 semillas (tareas 0-5) y predice test/test_geo.
# Uso:  sbatch --array=0-5 slurm/06_train.sbatch
#       sbatch --array=0 slurm/06_train.sbatch --predecir models/ser_foc_classifier_v2 --tag v2
#       sbatch --array=<tarea_ganadora> slurm/06_train.sbatch --loco Venezuela
#SBATCH --job-name=vh_train
#SBATCH --partition=gpu_a100,gpu_l40,gpu_h100
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=/path/to/vardial_hisp/logs/train_%A_%a.log
source /path/to/vardial_hisp/env.sh
$PY $VH/scripts/06_train.py --tarea $SLURM_ARRAY_TASK_ID "$@"
