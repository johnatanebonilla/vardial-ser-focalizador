#!/bin/bash
#SBATCH --job-name=vh_ctrl
#SBATCH --partition=gpu_a100,gpu_l40,gpu_h100
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=00:40:00
#SBATCH --output=/path/to/vardial_hisp/logs/ctrl_%A_%a.log
source /path/to/vardial_hisp/env.sh
$PY $VH/work_d_control/06g_control.py $1 $SLURM_ARRAY_TASK_ID
