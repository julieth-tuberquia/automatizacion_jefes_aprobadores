from rapidfuzz import process, fuzz
import pandas as pd

UMBRAL_FUZZY = 65


def construir_lista_jefes(planta_activa: pd.DataFrame) -> list:
    """
    Construye la lista de jefes directamente desde la tabla
    gh_hec_PlantaActiva.
    """

    lista = (
        planta_activa["Nombre_Completo"]
        .dropna()
        .astype(str)
        .str.upper()
        .str.strip()
        .drop_duplicates()
        .tolist()
    )

    print(f"{len(lista)} jefes encontrados en Planta Activa")

    return lista


def crear_buscar_jefe(lista_jefes: list, umbral: int = UMBRAL_FUZZY):

    def buscar_jefe(nombre):

        if pd.isna(nombre):
            return None

        nombre = str(nombre).upper().strip()

        if nombre == "":
            return None

        match = process.extractOne(
            nombre,
            lista_jefes,
            scorer=fuzz.token_set_ratio,
        )

        if match and match[1] >= umbral:
            return match[0]

        return None

    return buscar_jefe
