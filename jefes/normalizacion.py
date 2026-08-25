import pandas as pd


def normalizar_identificacion(valor):
    """Normaliza una identificación (cedula) eliminando puntos, espacios y formatos decimales."""
    if pd.isna(valor):
        return None
    valor = str(valor).strip()
    valor = valor.replace(" ", "").replace(".", "").replace("-", "")
    if valor.endswith(".0"):
        valor = valor[:-2]
    if valor == "":
        return None
    try:
        valor_num = float(valor)
        if valor_num.is_integer():
            valor = str(int(valor_num))
    except Exception:
        pass
    return valor


def normalizar_lista(lista):
    return [normalizar_identificacion(x) for x in lista if normalizar_identificacion(x)]
