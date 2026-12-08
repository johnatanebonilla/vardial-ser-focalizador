#!/bin/bash
# E1b. spaCy es_dep_news_trf en GPU sobre los candidatos ambiguos. Cada tarea procesa
# las unidades u % N == tarea, con el modelo cargado una sola vez.
# Uso:  sbatch --array=0-15 slurm/01b_spacy.sbatch hisp   (col: --array=0-3)
# Relanzar una sola tarea k de N:  sbatch --array=k slurm/01b_spacy.sbatch hisp N
#SBATCH --job-name=vh_spacy
#SBATCH --partition=gpu_a100,gpu_l40,gpu_h100
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=04:00:00
#SBATCH --output=/path/to/vardial_hisp/logs/spacy_%A_%a.log
source /path/to/vardial_hisp/env.sh
$PY $VH/scripts/01b_spacy.py --fuente ${1:-hisp} --tareas ${2:-$SLURM_ARRAY_TASK_COUNT} --tarea $SLURM_ARRAY_TASK_ID
