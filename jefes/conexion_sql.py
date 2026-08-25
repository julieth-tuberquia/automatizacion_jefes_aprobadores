import pandas as pd
import pyodbc
from .normalizacion import normalizar_identificacion


def obtener_colaboradores() -> pd.DataFrame:
    """Conecta a SQL Server y devuelve el DataFrame de colaboradores."""

    conexion = pyodbc.connect(
        "DRIVER={ODBC Driver 18 for SQL Server};"
        "SERVER=DATAWAREHOUSE;"
        "DATABASE=DW_GH_STAGE;"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )

    query = """
    WITH UltimoRegistro AS
    (
        SELECT *,
               ROW_NUMBER() OVER
               (
                   PARTITION BY CEDULATEXTO
                   ORDER BY Modificado DESC
               ) AS rn
        FROM DW_GH_STAGE.dbo.ListaActualizacionDatos
    )

    SELECT *
    FROM UltimoRegistro
    WHERE rn = 1
    """

    print("Consultando SQL Server...")

    df = pd.read_sql(query, conexion)

    conexion.close()

    print(f"[OK] {len(df)} registros traídos de SQL")

    return df


def obtener_planta_activa():
    """Obtiene la Planta Activa desde SQL Server y devuelve únicamente Colombia."""

    conexion = pyodbc.connect(
        "DRIVER={ODBC Driver 18 for SQL Server};"
        "SERVER=DATAWAREHOUSE;"
        "DATABASE=DW_GH;"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )

    query = """
        SELECT *
        FROM [DW_GH].[dbo].[gh_hec_PlantaActiva]
    """

    print("Consultando Planta Activa en SQL Server...")

    df = pd.read_sql(query, conexion)
    conexion.close()

    df.columns = df.columns.str.strip()

    df["Pais"] = df["Pais"].astype(str).str.upper().str.strip()

    total = len(df)

    df = df[df["Pais"] == "COLOMBIA"].copy()

    print(f"[OK] Filtro país: {len(df)} de {total} registros son de Colombia")

    cedulas_activas = (
        df["Cedula"]
        .dropna()
        .astype(str)
        .str.replace(".0", "", regex=False)
        .str.strip()
        .tolist()
    )

    cedulas_activas = [normalizar_identificacion(x) for x in cedulas_activas]
    cedulas_activas = [x for x in cedulas_activas if x]

    print(f"[OK] {len(cedulas_activas)} empleados activos")

    return df, cedulas_activas
