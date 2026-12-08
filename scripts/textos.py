"""Normalización de texto compartida (copiada de src/data.py, sin cambios de lógica)."""
import re
import unicodedata

GROUP_PREFIX = 45          # caracteres de prefijo que definen una "plantilla"

_URL = re.compile(r"https?://\S+|www\.\S+")
_MENTION = re.compile(r"@\w+")
_WS = re.compile(r"\s+")


def normalize_text(s):
    """Normalizacion generica: URLs y menciones a placeholder, espacios colapsados.

    No baja a minusculas ni quita acentos: de eso se encarga cada tokenizer.
    """
    s = unicodedata.normalize("NFC", str(s))
    s = s.replace("\xa0", " ").replace("​", "")
    s = _URL.sub("URL", s)
    s = _MENTION.sub("@USER", s)
    return _WS.sub(" ", s).strip()


def group_key(text_norm):
    """Clave de agrupamiento: prefijo en minusculas sin puntuacion ni espacios."""
    k = unicodedata.normalize("NFKD", text_norm.lower())
    k = "".join(c for c in k if not unicodedata.combining(c))
    k = re.sub(r"[^a-z0-9 ]", "", k)
    k = _WS.sub(" ", k).strip()
    return k[:GROUP_PREFIX]