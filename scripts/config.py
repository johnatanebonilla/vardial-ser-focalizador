import os

VH = os.environ.get("VH", "/path/to/vardial_hisp")

DATA = os.path.join(VH, "data")
RAW_HISP = os.path.join(DATA, "raw")
RAW_COL = os.path.join(DATA, "raw_col", "data")
RAW_SER_SPACY = os.path.join(DATA, "raw_ser")
EXTRACCION = os.path.join(DATA, "extraccion")
SER = os.path.join(DATA, "ser")
LABELED = os.path.join(DATA, "labeled")

SPACY_MODEL = "es_dep_news_trf"

OUT = os.path.join(VH, "out")
MODELS = os.path.join(VH, "models")

LABELS = ["COP", "EC", "SF", "SH"]
META = ["user_id", "YYYY-MM-DD", "tweet", "replies", "retweets", "likes", "country", "city"]

FUENTES = {

    "hisp": (RAW_HISP, "tweet_hisp_*.parquet"),
    "col": (RAW_COL, "train-*.parquet"),
}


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

SIGLAS_EXCLUIDAS = {"SOS"}
