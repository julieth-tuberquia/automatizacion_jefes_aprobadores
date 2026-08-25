import pandas as pd
from .conexion_sql import obtener_colaboradores, obtener_planta_activa
from rapidfuzz import process, fuzz


def run(
    salida_base: str = r"C:\Users\aprendizpeoplea2\Desktop",
):

    # ==========================
    # Leer información desde SQL
    # ==========================
    colaboradores = obtener_colaboradores()
    planta_activa, cedulas_activas = obtener_planta_activa()

    colaboradores.columns = colaboradores.columns.str.strip()

    if "CEDULATEXTO" not in colaboradores.columns:
        raise Exception(
            "No se encontró la columna CEDULATEXTO en ListaActualizacionDatos."
        )

    # ==========================
    # Lista de empleados activos
    # ==========================
    cedulas_activas = (
        planta_activa["Cedula"]
        .dropna()
        .astype(str)
        .str.replace(".0", "", regex=False)
        .str.strip()
        .tolist()
    )

    colaboradores_ids = (
        colaboradores["CEDULATEXTO"].dropna().astype(str).str.strip().tolist()
    )

    sql_set = set(colaboradores_ids)
    active_set = set(cedulas_activas)

    print(f"Total cédulas SQL: {len(sql_set)}")
    print(f"Total cédulas activas: {len(active_set)}")
    print(f"Intersección: {len(sql_set.intersection(active_set))}")

    colaboradores = colaboradores[colaboradores["CEDULATEXTO"].isin(active_set)].copy()

    print(f"Colaboradores activos: {len(colaboradores)}")

    # ==========================
    # Lista de jefes desde Planta Activa
    # ==========================

    planta_jefes = planta_activa.copy()

    planta_jefes["Nombre_Normalizado"] = (
        planta_jefes["Nombre_Completo"].fillna("").astype(str).str.upper().str.strip()
    )

    planta_jefes["Cedula"] = (
        planta_jefes["Cedula"]
        .astype(str)
        .str.replace(".0", "", regex=False)
        .str.strip()
    )

    lista_jefes = planta_jefes["Nombre_Normalizado"].unique().tolist()

    mapa_jefe_cedula = dict(
        zip(
            planta_jefes["Nombre_Normalizado"],
            planta_jefes["Cedula"],
        )
    )

    mapa_jefe_cargo = dict(
        zip(
            planta_jefes["Nombre_Normalizado"],
            planta_jefes["Cargo"],
        )
    )

    print(f"Jefes encontrados en Planta Activa: {len(lista_jefes)}")

    # ==========================
    # Fuzzy Matching
    # ==========================

    print("Ejecutando fuzzy matching...")

    def buscar_jefe(nombre):
        if pd.isna(nombre):
            return None

        nombre = str(nombre).upper().strip()

        if nombre == "":
            return None

        # Coincidencia exacta
        if nombre in mapa_jefe_cedula:
            return nombre

        # Fuzzy
        match = process.extractOne(
            nombre,
            lista_jefes,
            scorer=fuzz.token_set_ratio,
        )

        if match and match[1] >= 90:
            return match[0]

        return None

    colaboradores["JEFE_OFICIAL"] = colaboradores["JEFECOLABORADOR"].apply(buscar_jefe)

    print("Fuzzy matching completado")

    # ==========================
    # Obtener la cédula del jefe
    # ==========================

    colaboradores["CEDULA_JEFE"] = colaboradores["JEFE_OFICIAL"].map(mapa_jefe_cedula)
    colaboradores["CARGO_JEFE"] = colaboradores["JEFE_OFICIAL"].map(mapa_jefe_cargo)

    # ==========================
    # Resultado final
    # ==========================

    columnas_finales = [
        "JEFE_OFICIAL",
        "CEDULA_JEFE",
        "CARGO_JEFE",
        "NOMBRECOMPLETO",
        "CARGO",
    ]

    if "CEDULATEXTO" in colaboradores.columns:
        columnas_finales.insert(3, "CEDULATEXTO")

    resultado = colaboradores[columnas_finales].copy()

    if resultado.empty:
        raise Exception("El resultado final quedó vacío.")

    resultado = resultado.sort_values(["JEFE_OFICIAL", "NOMBRECOMPLETO"])

    # ==========================
    # Colaboradores sin jefe
    # ==========================
    
    sin_jefe = colaboradores[
        colaboradores["JEFECOLABORADOR"].isna()
        | (colaboradores["JEFECOLABORADOR"].astype(str).str.strip().eq(""))
    ].copy()
    
    print(f"\nSin jefe asignado: {len(sin_jefe)}")
    
    if not sin_jefe.empty:
        sin_jefe[
            [
                "NOMBRECOMPLETO",
                "CEDULATEXTO",
                "CARGO",
                "JEFECOLABORADOR",
            ]
        ].to_excel(
            f"{salida_base}\\Sin_Jefe.xlsx",
            index=False,
        )
    
        print("[FILE] Archivo generado: Sin_Jefe.xlsx")
    
    
    # ==========================
    # Jefes no encontrados en Planta Activa
    # ==========================
    
    jefes_no_encontrados = colaboradores[
        colaboradores["JEFECOLABORADOR"].notna()
        & (colaboradores["JEFECOLABORADOR"].astype(str).str.strip().ne(""))
        & colaboradores["JEFE_OFICIAL"].isna()
    ].copy()
    
    print(f"Jefes no encontrados: {len(jefes_no_encontrados)}")
    
    if not jefes_no_encontrados.empty:
        jefes_no_encontrados[
            [
                "NOMBRECOMPLETO",
                "CEDULATEXTO",
                "CARGO",
                "JEFECOLABORADOR",
            ]
        ].to_excel(
            f"{salida_base}\\Jefes_No_Encontrados.xlsx",
            index=False,
        )
    
        print("[FILE] Archivo generado: Jefes_No_Encontrados.xlsx")
    
    # ==========================
    # Conteo por jefe
    # ==========================

    conteo = resultado.groupby("JEFE_OFICIAL")["NOMBRECOMPLETO"].count().reset_index()

    conteo.columns = [
        "JEFE_OFICIAL",
        "TOTAL_COLABORADORES",
    ]

    conteo = conteo.sort_values(
        "TOTAL_COLABORADORES",
        ascending=False,
    )

    conteo.to_excel(
        f"{salida_base}\\Colaboradores_por_Jefe.xlsx",
        index=False,
    )

    print("[FILE] Archivo generado: Colaboradores_por_Jefe.xlsx")

 
    
    # ==========================
    # Archivo final
    # ==========================

    salida = f"{salida_base}\\Jefes_y_Colaboradores.xlsx"


    

    resultado.to_excel(
        salida,
        index=False,
    )

    print("\n[OK] PROCESO TERMINADO CORRECTAMENTE")
    print("[FILE] Archivo generado en:", salida)


if __name__ == "__main__":
    run()