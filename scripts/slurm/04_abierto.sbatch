#!/bin/bash
# E4. Anotador abierto con vLLM sobre un CSV id,tweet; una parte por tarea del array.
# Modelos (decisión del investigador, 21-oct): gemma-4-31B-it sin y con razonamiento,
# Mistral-Medium-3.5-128B sin razonamiento (FP8, 2 GPU: añadir --gres=gpu:2 al sbatch y --tp 2).
# Uso:
#   sbatch --array=0-3 slurm/04_abierto.sbatch data/abierto/hisp.csv --modelo gemma-4-31B-it \
#          --tag gemma_nothink --chat-kwargs '{"enable_thinking": false}'
#   sbatch --array=0-3 slurm/04_abierto.sbatch data/abierto/hisp.csv --modelo gemma-4-31B-it \
#          --tag gemma_think --chat-kwargs '{"enable_thinking": true}' --temperature 0.6
#   sbatch --gres=gpu:2 --array=0-1 slurm/04_abierto.sbatch data/abierto/hisp.csv \
#          --modelo Mistral-Medium-3.5-128B --tag mistral_nothink --chat-kwargs '{"reasoning_effort": "none"}' --tp 2
# Usa venv_vllm (vLLM instalado aparte: el vLLM compartido no corre en los nodos Leap 16).
#SBATCH --job-name=vh_abierto
#SBATCH --partition=gpu_a100,gpu_h100
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=128G
#SBATCH --time=08:00:00
#SBATCH --output=/path/to/vardial_hisp/logs/abierto_%A_%a.log
source /path/to/vardial_hisp/env.sh
# Triton compila cuda_utils.c con gcc y necesita Python.h; los nodos Leap 16 no traen python313-devel,
# así que se usan las cabeceras extraídas del RPM python313-devel-3.13.13-160000.1.1 (misma versión del nodo).
export CPATH=$VH/sysroot/usr/include/python3.13${CPATH:+:$CPATH}
# FlashInfer compila al vuelo su muestreador top-p/top-k (pide ninja y nvcc); se usa el de PyTorch.
export VLLM_USE_FLASHINFER_SAMPLER=0
ENTRADA=$1; shift
$VH/venv_vllm/bin/python $VH/scripts/04_anotador_abierto.py --entrada $ENTRADA \
    --tareas $SLURM_ARRAY_TASK_COUNT --tarea $SLURM_ARRAY_TASK_ID "$@"
