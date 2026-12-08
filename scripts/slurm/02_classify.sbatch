#!/bin/bash
# E2/E7. Clasifica el subcorpus ser, un país por tarea del array (21 países: 0-20).
# Uso:  sbatch --array=0-20 slurm/02_classify.sbatch <carpeta_modelo> <tag> [fuente]   (col: --array=0)
#   E2:  sbatch --array=0-20 slurm/02_classify.sbatch models/ser_foc_classifier_v2 v2
#SBATCH --job-name=vh_clasif
#SBATCH --partition=gpu_a100,gpu_l40,gpu_h100
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=06:00:00
#SBATCH --output=/path/to/vardial_hisp/logs/clasif_%A_%a.log
source /path/to/vardial_hisp/env.sh
$PY $VH/scripts/02_classify.py --modelo $1 --tag $2 --fuente ${3:-hisp} --tarea $SLURM_ARRAY_TASK_ID
