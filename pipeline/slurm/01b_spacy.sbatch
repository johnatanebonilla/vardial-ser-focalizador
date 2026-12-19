#!/bin/bash
#SBATCH --job-name=vh_spacy
#SBATCH --partition=gpu_a100,gpu_l40,gpu_h100
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=04:00:00
#SBATCH --output=/path/to/vardial_hisp/logs/spacy_%A_%a.log
source /path/to/vardial_hisp/env.sh
$PY $VH/scripts/01b_spacy.py --fuente ${1:-hisp} --tareas ${2:-$SLURM_ARRAY_TASK_COUNT} --tarea $SLURM_ARRAY_TASK_ID
