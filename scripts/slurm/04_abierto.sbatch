#!/bin/bash
#SBATCH --job-name=vh_abierto
#SBATCH --partition=gpu_a100,gpu_h100
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=128G
#SBATCH --time=08:00:00
#SBATCH --output=/path/to/vardial_hisp/logs/abierto_%A_%a.log
source /path/to/vardial_hisp/env.sh
export CPATH=$VH/sysroot/usr/include/python3.13${CPATH:+:$CPATH}
export VLLM_USE_FLASHINFER_SAMPLER=0
ENTRADA=$1; shift
$VH/venv_vllm/bin/python $VH/scripts/04_anotador_abierto.py --entrada $ENTRADA \
    --tareas $SLURM_ARRAY_TASK_COUNT --tarea $SLURM_ARRAY_TASK_ID "$@"
