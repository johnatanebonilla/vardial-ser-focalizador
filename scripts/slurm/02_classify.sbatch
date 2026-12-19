#!/bin/bash
#SBATCH --job-name=vh_clasif
#SBATCH --partition=gpu_a100,gpu_l40,gpu_h100
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=06:00:00
#SBATCH --output=/path/to/vardial_hisp/logs/clasif_%A_%a.log
source /path/to/vardial_hisp/env.sh
$PY $VH/scripts/02_classify.py --modelo $1 --tag $2 --fuente ${3:-hisp} --tarea $SLURM_ARRAY_TASK_ID
