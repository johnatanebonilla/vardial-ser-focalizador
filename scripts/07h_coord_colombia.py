"""Coordenadas de los 231 municipios del corpus de 234 ciudades (fuente col), para los mapas por círculos.

Fuentes, por orden: (1) map/puntoslocalidades_corregido.csv del artículo de Colombia, con los alias de src/geo.py;
(2) Natural Earth 10m populated places; (3) Nominatim (OpenStreetMap), una consulta por segundo con «municipio,
departamento, Colombia». Se guarda la fuente de cada coordenada. También el radio de captura de Rodríguez-Díaz et al.
(2018): 15 millas si la ciudad superaba 100.000 habitantes en el censo de 2005 y 7 millas en el resto. Como no tenemos el
censo, se toma 15 millas para las 31 ciudades colombianas de la colección de 21 países (Jiménez et al., 2018: todas
> 100.000 habitantes) y para las que Natural Earth da más de 100.000 habitantes; 7 millas en el resto.

Uso:  python scripts/07h_coord_colombia.py
Salida: data/geo/col_coordenadas.csv (city, adm1, lat, lon, fuente_coord, radio_millas)
"""
import json
import os
import re
import time
import unicodedata
import urllib.parse
import urllib.request

import geopandas as gpd
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(BASE)
OUT = os.path.join(BASE, "data", "geo", "col_coordenadas.csv")
ALIAS = {"barbosa antioquia": "barbosa", "barbosa santander": "barbosa santander", "morales": "morales bolivar",
         "santafe de antioquia": "santa fe de antioquia", "villanueva la guajira": "villanueva"}


def k(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z ]", " ", s).split())


CACHE = os.path.join(BASE, "data", "geo", "nominatim_cache.json")


def nominatim(city, dep):
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    clave = f"{city}|{dep}"
    if clave in cache:
        return tuple(cache[clave])
    q = urllib.parse.urlencode({"format": "json", "limit": 1, "countrycodes": "co", "q": f"{city}, {dep}, Colombia"})
    req = urllib.request.Request("https://nominatim.openstreetmap.org/search?" + q,
                                 headers={"User-Agent": "research-geocoder/1.0"})
    js = None
    for intento in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                js = json.load(r)
            break
        except Exception:
            time.sleep(5 * (intento + 1))
    time.sleep(1.1)
    res = (float(js[0]["lat"]), float(js[0]["lon"])) if js else (None, None)
    if js is not None:
        cache[clave] = res
        json.dump(cache, open(CACHE, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    return res


def main():
    c = pd.read_csv(os.path.join(BASE, "results", "tables", "tasas_ciudad.csv"))
    c = c[c.fuente == "col"][["city", "adm1"]].drop_duplicates()
    nombre = c.city.str.replace(r"\s+(Antioquia|Santander|La Guajira|Casanare)$", "", regex=True)
    c["k"] = [ALIAS.get(k(x), k(x)) for x in c.city]
    p = pd.read_csv(os.path.join(ROOT, "map", "puntoslocalidades_corregido.csv")).dropna(subset=["city"])
    p["k"] = p.city.map(k)
    p = p.drop_duplicates("k").set_index("k")
    ne = gpd.read_file(os.path.join(BASE, "data", "geo", "ne_10m_populated_places", "ne_10m_populated_places.shp"))
    ne = ne[ne.ADM0NAME == "Colombia"].copy()
    ne["k"] = ne.NAME.map(k)
    ne = ne.sort_values("POP_MAX", ascending=False).drop_duplicates("k").set_index("k")
    hisp = pd.read_csv(os.path.join(BASE, "data", "geo", "ciudad_adm1.csv"))
    grandes = {k(x) for x in hisp[(hisp.fuente == "hisp") & (hisp.country == "Colombia")].city}
    filas = []
    for (_, r), nom in zip(c.iterrows(), nombre):
        if r.k in p.index:
            lat, lon, f = p.loc[r.k, "lat"], p.loc[r.k, "long"], "puntoslocalidades"
        elif r.k in ne.index:
            lat, lon, f = ne.loc[r.k, "LATITUDE"], ne.loc[r.k, "LONGITUDE"], "naturalearth"
        else:
            lat, lon = nominatim(nom, r.adm1)
            f = "nominatim" if lat is not None else "sin_coordenadas"
        pob = ne.loc[r.k, "POP_MAX"] if r.k in ne.index else 0
        radio = 15 if (r.k in grandes or pob > 100_000) else 7
        filas.append({"city": r.city, "adm1": r.adm1, "lat": lat, "lon": lon, "fuente_coord": f, "radio_millas": radio})
    t = pd.DataFrame(filas)
    t.to_csv(OUT, index=False)
    print(t.fuente_coord.value_counts().to_string())
    print(t.radio_millas.value_counts().to_string())


if __name__ == "__main__":
    main()
