#!/bin/bash
# VarDial: codificaciones con tres modelos (tipología de 150 errores, 61 SF de España), bloques de 10, mismo sistema que Claude.
# Copiar antes scripts/coding/04c_codificador.py, sistema_<tarea>.txt y bloques_<tarea>.jsonl a $VH/work_b_v3/. Uso:
#   sbatch 04c.sbatch --modelo gemma-4-31B-it --tag gemma --chat-kwargs '{"enable_thinking": false}' --tarea tipologia
#   sbatch --gres=gpu:2 04c.sbatch --modelo Mistral-Medium-3.5-128B --tag mistral --chat-kwargs '{"reasoning_effort": "none"}' --tp 2 --tarea espana
#SBATCH --job-name=vh_cod
#SBATCH --partition=gpu_a100,gpu_h100
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=128G
#SBATCH --time=02:00:00
#SBATCH --output=/path/to/vardial_hisp/logs/cod_%j.log
source /path/to/vardial_hisp/env.sh
export CPATH=$VH/sysroot/usr/include/python3.13${CPATH:+:$CPATH}
export VLLM_USE_FLASHINFER_SAMPLER=0
$VH/venv_vllm/bin/python $VH/work_b_v3/04c_codificador.py "$@"
