#!/bin/bash
# VarDial opción b: anotador v3 (bloques de 10, mismo sistema que Claude).
# Copiar antes scripts/v3/04v3_anotador.py, sistema_v3.txt y bloques_v3_<parte>.jsonl a $VH/work_b_v3/. Uso:
#   sbatch 04v3.sbatch --modelo gemma-4-31B-it --tag gemma_v3 --chat-kwargs '{"enable_thinking": false}' --parte ajuste --ronda R0
#   sbatch --gres=gpu:2 04v3.sbatch --modelo Mistral-Medium-3.5-128B --tag mistral_v3 --chat-kwargs '{"reasoning_effort": "none"}' --tp 2 --parte ajuste --ronda R0
#SBATCH --job-name=vh_v3
#SBATCH --partition=gpu_a100,gpu_h100
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=128G
#SBATCH --time=02:00:00
#SBATCH --output=/path/to/vardial_hisp/logs/v3_%j.log
source /path/to/vardial_hisp/env.sh
export CPATH=$VH/sysroot/usr/include/python3.13${CPATH:+:$CPATH}
export VLLM_USE_FLASHINFER_SAMPLER=0
$VH/venv_vllm/bin/python $VH/work_b_v3/04v3_anotador.py "$@"
