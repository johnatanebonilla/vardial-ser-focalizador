#!/bin/bash
#SBATCH --job-name=vh_gctl
#SBATCH --partition=gpu_a100,gpu_h100
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=128G
#SBATCH --time=02:00:00
#SBATCH --output=/path/to/vardial_hisp/logs/gctl_%j.log
source /path/to/vardial_hisp/env.sh
export CPATH=$VH/sysroot/usr/include/python3.13${CPATH:+:$CPATH}
export VLLM_USE_FLASHINFER_SAMPLER=0
$VH/venv_vllm/bin/python $VH/work_b_v3/04v3_anotador_sistema.py "$@"
