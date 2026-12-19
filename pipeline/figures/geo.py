import os

import geopandas as gpd

GEO = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data")
NE_DIR = os.environ.get("NE_DIR", GEO)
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
