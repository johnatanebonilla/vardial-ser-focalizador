# Se despliega en $VH/env.sh. Cargar en cada sbatch y sesión: source /path/to/vardial_hisp/env.sh
# En lustre solo va lo computacional; /home está casi lleno, así que las cachés van aquí.
export VH=/path/to/vardial_hisp
export HF_HOME=$VH/cache/hf
export PIP_CACHE_DIR=$VH/cache/pip
export TMPDIR=$VH/cache/tmp
export XDG_CACHE_HOME=$VH/cache
export PY=$VH/venv/bin/python
export PYTHONPATH=$VH/scripts
export PYTHONUNBUFFERED=1
# hf_xet falla al escribir en lustre ("File reconstruction error: Bad address"): descarga por HTTP normal
export HF_HUB_DISABLE_XET=1
