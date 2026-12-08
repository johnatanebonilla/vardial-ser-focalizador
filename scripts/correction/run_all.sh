#!/bin/sh
# Opción a: reproduce todas las cifras de results/correction/. Solo CPU, unos 2 minutos.
# Uso (desde cualquier carpeta):  PRIV=/path/to/private sh scripts/correction/run_all.sh [--traer]
#   PRIV     carpeta con las copias que no se distribuyen (clave.csv, ciega.csv, a_lustre/); ver README
#   --traer  vuelve a copiar del clúster (host ssh "lustre", solo lectura allí) las entradas y repite la lectura
#            del corpus en un nodo (lustre_pred_corpus.py).
# Sin PRIV solo corre 05_auditoria_tasas_kappa.py, que lee únicamente data/human_audit_labels.csv.
set -e
AQUI="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$AQUI/../.." && pwd)"
VH="${VH:-/path/to/vardial_hisp}"
OUT="$REPO/results/correction"
export PYTHONIOENCODING=utf-8
mkdir -p "$OUT"

if [ "$1" = "--traer" ]; then
  : "${PRIV:?define PRIV}"
  mkdir -p "$PRIV/a_lustre/preds"
  cd "$PRIV/a_lustre"
  scp -q -o BatchMode=yes "lustre:$VH/data/gold/splits_hisp.parquet" "lustre:$VH/out/abierto/hisp_*_nothink_t*.csv" \
      "lustre:$VH/out/muestra/poblacion.csv" .
  scp -q -o BatchMode=yes "lustre:$VH/out/train_hisp/pred_*.parquet" preds/
  ssh -o BatchMode=yes lustre "mkdir -p $VH/work_a_correccion"
  scp -q "$AQUI/lustre_pred_corpus.py" "lustre:$VH/work_a_correccion/"
  ssh -o BatchMode=yes lustre "srun -p standard --cpus-per-task 4 --mem 16G --time 00:30:00 bash -c 'source $VH/env.sh; \$PY \$VH/work_a_correccion/lustre_pred_corpus.py'"
  scp -q "lustre:$VH/work_a_correccion/pred_corpus_muestra.csv" .
fi

cd "$AQUI"
if [ -z "$PRIV" ] || [ ! -f "$PRIV/clave.csv" ]; then
  echo "PRIV no definido o sin clave.csv: se salta 00-04 y 06-10 (necesitan los datos privados)"
  PASOS="05_auditoria_tasas_kappa.py"
else
  export PRIV
  PASOS="00_datos.py 01_tasas_corregidas.py 02_modelos_vs_humano.py 03_ic_ponderadas.py 04_dudoso.py 05_auditoria_tasas_kappa.py 06_brecha_niveles.py 07_tabla_paises.py 08_pooling_parcial.py 09_precision_humana_diseno.py 10_votos.py"
fi
for s in $PASOS; do
  echo "== $s"
  python "$s" > "$OUT/log_${s%.py}.txt"
done
echo "Listo: tablas en $OUT"
