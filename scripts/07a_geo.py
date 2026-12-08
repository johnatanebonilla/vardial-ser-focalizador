"""E7. Ciudad → unidad de primer nivel (provincia / estado / departamento) para el análisis granular.

tweet_hisp: 332 ciudades de 21 países. Las coordenadas salen de Natural Earth 10m
populated places (emparejando nombre y país) o de data/geo/coordenadas_manuales.csv, que
tiene prioridad: las 46 sin pareja y 3 parejas erróneas de NE (Ambato, Mazatlán y Villa
Nueva, que por las menciones de los tweets es Villa Nueva de Guaymallén, Mendoza). La
unidad se asigna por punto en polígono con NE 10m admin-1, corregido en scripts/geo.py (el ADM1NAME de los lugares de NE
no es fiable: pone Bahía Blanca en la Ciudad de Buenos Aires); un punto costero que cae al
mar toma el polígono más cercano. Puerto Rico y Cuba (una ciudad) son una sola unidad.

tweet_col_new (Colombia, 234 ciudades): el departamento de v2 (data_2026/ciudad_departamento.csv);
Guadalupe, Providencia y Riosucio son ambiguas y quedan sin departamento, como en v2.

Uso:  python scripts/07a_geo.py
Salida: data/geo/ciudad_adm1.csv (fuente, country, city, adm1, adm1_code, lat, lon)
"""
import glob
import os
import re
import unicodedata

import geopandas as gpd
import pandas as pd
import pyarrow.parquet as pq

from geo import cargar_adm1

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEO = os.path.join(BASE, "data", "geo")
LAB = os.path.join(BASE, "data", "labeled", "hisp")
DEP_V2 = os.path.join(os.path.dirname(BASE), "data_2026", "ciudad_departamento.csv")
ADM0 = {"Republica Dominicana": "Dominican Republic", "USA": "United States of America"}


def nz(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z ]", "", s).strip()


def ciudades(fuente):
    t = [pq.read_table(f, columns=["country", "city"]).to_pandas().drop_duplicates()
         for f in glob.glob(os.path.join(LAB, fuente, "*.parquet"))]
    return pd.concat(t, ignore_index=True)


def main():
    c = ciudades("hisp")
    P = gpd.read_file(os.path.join(GEO, "ne_10m_populated_places", "ne_10m_populated_places.shp"))
    P["k"], P["k2"] = P.NAMEASCII.map(nz), P.NAME.map(nz)
    man = pd.read_csv(os.path.join(GEO, "coordenadas_manuales.csv"))
    man["k"] = man.country + "|" + man.city.map(nz)
    man = man.set_index("k")
    lat, lon = [], []
    for r in c.itertuples():
        k = r.country + "|" + nz(r.city)
        if k in man.index:
            lat.append(man.loc[k, "lat"]), lon.append(man.loc[k, "lon"])
            continue
        q = P[(P.ADM0NAME == ADM0.get(r.country, r.country)) & ((P.k == nz(r.city)) | (P.k2 == nz(r.city)))]
        q = q.sort_values("POP_MAX", ascending=False)
        if q.empty:
            raise SystemExit(f"sin coordenadas: {r.country} / {r.city} (añadir a coordenadas_manuales.csv)")
        lat.append(q.iloc[0].LATITUDE), lon.append(q.iloc[0].LONGITUDE)
    c["lat"], c["lon"] = lat, lon

    A = cargar_adm1()[["adm1_code", "name", "geometry"]]
    g = gpd.GeoDataFrame(c, geometry=gpd.points_from_xy(c.lon, c.lat), crs=4326)
    j = gpd.sjoin(g, A, how="left", predicate="within").drop(columns="index_right")
    mar = j.name.isna()
    if mar.any():
        cerca = gpd.sjoin_nearest(g[mar.values].to_crs(3857), A.to_crs(3857), how="left")
        j.loc[mar, ["adm1_code", "name"]] = cerca[["adm1_code", "name"]].values
    j = pd.DataFrame(j.drop(columns="geometry")).rename(columns={"name": "adm1"})
    j.insert(0, "fuente", "hisp")

    col = ciudades("col")
    dep = pd.read_csv(DEP_V2)
    col = col.merge(dep[["city", "department", "metodo"]].rename(columns={"department": "adm1"}), on="city", how="left")
    falta = col.adm1.isna() & (col.metodo != "AMBIGUO")
    if falta.any():
        raise SystemExit(f"ciudades de col sin departamento: {col[falta].city.tolist()}")
    print("col, ambiguas sin departamento (como en v2):", col[col.metodo == "AMBIGUO"].city.tolist())
    col = col.drop(columns="metodo")
    col.insert(0, "fuente", "col")
    out = pd.concat([j, col], ignore_index=True)[["fuente", "country", "city", "adm1", "adm1_code", "lat", "lon"]]
    out.to_csv(os.path.join(GEO, "ciudad_adm1.csv"), index=False)
    print(out.groupby(["fuente", "country"]).agg(ciudades=("city", "size"), unidades=("adm1", "nunique")).to_string())


if __name__ == "__main__":
    main()
