"""Rutas y constantes únicas del experimento VarDial (hisp-model).

El repositorio es el local (vardial_hisp/). En lustre (VH) solo vive lo computacional:
código desplegado, datos crudos e intermedios, entorno, modelos y out/, la bandeja de
salidas pequeñas (conteos, métricas) que se traen a local.
"""
import os

VH = os.environ.get("VH", "/path/to/vardial_hisp")

DATA = os.path.join(VH, "data")
RAW_HISP = os.path.join(DATA, "raw")              # ANONYMOUS/tweet_hisp (75 parquet)
RAW_COL = os.path.join(DATA, "raw_col", "data")   # ANONYMOUS/tweet_col_new (validación)
RAW_SER_SPACY = os.path.join(DATA, "raw_ser")     # ANONYMOUS/ser = decisiones spaCy trf 2024
EXTRACCION = os.path.join(DATA, "extraccion")     # salida de 01_extraer por unidad
SER = os.path.join(DATA, "ser")                   # subcorpus ser por país
LABELED = os.path.join(DATA, "labeled")

SPACY_MODEL = "es_dep_news_trf"      # el de la extracción de 2024 (src/ser_search.py)

OUT = os.path.join(VH, "out")          # se trae a local: results/
MODELS = os.path.join(VH, "models")

LABELS = ["COP", "EC", "SF", "SH"]
META = ["user_id", "YYYY-MM-DD", "tweet", "replies", "retweets", "likes", "country", "city"]

FUENTES = {
    # nombre: (carpeta, patrón de archivos)
    "hisp": (RAW_HISP, "tweet_hisp_*.parquet"),
    "col": (RAW_COL, "train-*.parquet"),
}

# --- Formas de ser ---------------------------------------------------------------
# Criterio de 2024: spaCy es_dep_news_trf, lema "ser". Aquí las formas que solo pueden
# ser de ser entran directo y las que comparten forma con otro lema (ir, era, son,
# seria) pasan por spaCy en GPU. El infinitivo se excluye: ningún SF/SH/EC lo lleva
# (codificación de los 1.449 SF de v2) y 2024 no tiene ningún tweet con solo infinitivo.
# sido/siendo se mantienen porque 2024 los incluyó. sera, sería, sos... se incluyen
# aunque el lematizador de 2024 los perdiera (ver results/eval/validacion_filtro.md).
INEQUIVOCAS = [
    "es", "eres", "soy", "somos", "sois", "sos",
    "sea", "seas", "seamos", "seáis", "seais", "sean",
    "seré", "será", "serás", "seremos", "seréis", "serán",
    "sere", "sera", "seras", "seran", "sereis",
    "sería", "serías", "seríamos", "seríais", "serían", "seriamos", "seriais", "serian",
    "sido", "siendo", "siéndolo", "siendolo", "éramos", "eramos", "erais",
]
AMBIGUAS = [
    "era", "eran", "eras", "son", "seria", "serias",
    "fue", "fui", "fuiste", "fuimos", "fuisteis", "fueron",
    "fuera", "fueras", "fuéramos", "fueramos", "fuerais", "fueran",
    "fuese", "fueses", "fuésemos", "fuesemos", "fueseis", "fuesen",
    "fuere", "fueren",
]
# "SOS" en mayúsculas es la sigla, no el voseo: se descarta antes de enrutar.
SIGLAS_EXCLUIDAS = {"SOS"}
