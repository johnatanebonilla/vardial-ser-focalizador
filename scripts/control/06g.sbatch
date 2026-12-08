#!/bin/bash
# E6g. Controles de la ablación (--control 0-8) y LOCO con semillas 1337 y 2024 (--loco 0-41).
# Copiar antes scripts/control/06g_control.py a $VH/work_d_control/ ($VH se define en env.sh). Cada tarea entrena un
# modelo (de dos a cuatro minutos en una A100, L40 o H100), predice test y test_geo y borra los pesos.
# Uso:  sbatch --array=0-8 06g.sbatch --control
#       sbatch --array=0-41 06g.sbatch --loco
#SBATCH --job-name=vh_ctrl
#SBATCH --partition=gpu_a100,gpu_l40,gpu_h100
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=00:40:00
#SBATCH --output=/path/to/vardial_hisp/logs/ctrl_%A_%a.log
source /path/to/vardial_hisp/env.sh
$PY $VH/work_d_control/06g_control.py $1 $SLURM_ARRAY_TASK_ID
