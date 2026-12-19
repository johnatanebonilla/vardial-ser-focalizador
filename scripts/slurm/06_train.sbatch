#!/bin/bash
#SBATCH --job-name=vh_train
#SBATCH --partition=gpu_a100,gpu_l40,gpu_h100
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=04:00:00
#SBATCH --output=/path/to/vardial_hisp/logs/train_%A_%a.log
source /path/to/vardial_hisp/env.sh
$PY $VH/scripts/06_train.py --tarea $SLURM_ARRAY_TASK_ID "$@"
