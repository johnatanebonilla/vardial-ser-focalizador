"""Polígonos de primer nivel (Natural Earth 10m admin-1) con las correcciones verificadas.

NE 10m tiene intercambiados los nombres de Napo y Tungurahua (Ecuador): el polígono llamado
"Napo" es el de GeoNames "Provincia del Tungurahua" (contiene Ambato) y viceversa. Se
detectó comparando `name` con `gn_name` en los 21 países; las demás diferencias son solo
grafías (Lérida/Lleida, Orense/Ourense...).

Los shapefiles de Natural Earth (dominio público, https://www.naturalearthdata.com) no van en el
repositorio. Se descargan una vez y se dejan en data/geo/ o en la carpeta que indique $NE_DIR:
  ne_10m_admin_1_states_provinces/ne_10m_admin_1_states_provinces.shp   (10m cultural, admin-1; v5.1.1)
  ne_50m/ne_50m_admin_0_countries.shp                                   (50m cultural, admin-0; v5.1.1)
"""
import os

import geopandas as gpd

GEO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "geo")
NE_DIR = os.environ.get("NE_DIR", GEO)       # carpeta con los shapefiles de Natural Earth
SHP_ADM1 = os.path.join(NE_DIR, "ne_10m_admin_1_states_provinces", "ne_10m_admin_1_states_provinces.shp")
SHP_PAISES = os.path.join(NE_DIR, "ne_50m", "ne_50m_admin_0_countries.shp")
INTERCAMBIOS = {("Ecuador", "Napo"): "Tungurahua", ("Ecuador", "Tungurahua"): "Napo"}


def cargar_adm1():
    A = gpd.read_file(SHP_ADM1)
    for (pais, viejo), nuevo in INTERCAMBIOS.items():
        m = (A.admin == pais) & (A.gn_name.str.contains(nuevo, na=False))
        assert m.sum() == 1 and A.loc[m, "name"].iloc[0] == viejo, (pais, viejo)
    nombres = A.name.copy()
    for (pais, viejo), nuevo in INTERCAMBIOS.items():
        nombres[(A.admin == pais) & (A.name == viejo)] = nuevo
    A["name"] = nombres
    return A
