import re
import unicodedata

GROUP_PREFIX = 45

_URL = re.compile(r"https?://\S+|www\.\S+")
_MENTION = re.compile(r"@\w+")
_WS = re.compile(r"\s+")


def normalize_text(s):
    s = unicodedata.normalize("NFC", str(s))
    s = s.replace("\xa0", " ").replace("​", "")
    s = _URL.sub("URL", s)
    s = _MENTION.sub("@USER", s)
    return _WS.sub(" ", s).strip()


def group_key(text_norm):
    k = unicodedata.normalize("NFKD", text_norm.lower())
    k = "".join(c for c in k if not unicodedata.combining(c))
    k = re.sub(r"[^a-z0-9 ]", "", k)
    k = _WS.sub(" ", k).strip()
    return k[:GROUP_PREFIX]
