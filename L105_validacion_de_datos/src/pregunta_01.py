
import pandas as pd
import json
import re
from pathlib import Path


def main():

    ruta = Path("data/ventas.csv.gz")
    carpeta_salida = Path("submission")
    carpeta_salida.mkdir(parents=True, exist_ok=True)

    # Leer el archivo conservando los valores originales como texto
    df = pd.read_csv(
        ruta,
        compression="gzip",
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig"
    )

    # Normalizar únicamente los encabezados
    df.columns = [
        str(columna).replace("\ufeff", "").strip().lower().replace(" ", "_")
        for columna in df.columns
    ]

    columnas_requeridas = [
        "supplier_id",
        "supplier",
        "country",
        "city",
        "purchase_date",
        "amount",
        "discount",
        "weight",
        "units",
        "unit_price",
        "contact_email"
    ]

    # Columnas faltantes y columnas inesperadas
    missing_required_columns = sorted(
        set(columnas_requeridas) - set(df.columns)
    )

    unexpected_columns = sorted(
        set(df.columns) - set(columnas_requeridas)
    )

    # Valores faltantes: celdas vacías o N/A
    missing_value_count_by_column = {}

    for columna in df.columns:
        valores = df[columna].astype(str).str.strip()
        missing_value_count_by_column[columna] = int(
            (valores.eq("") | valores.str.upper().eq("N/A")).sum()
        )

    # Filas duplicadas completas
    duplicate_row_count = int(df.duplicated().sum())

    # Filas cuyo supplier_id aparece más de una vez
    if "supplier_id" in df.columns:
        ids = df["supplier_id"].astype(str).str.strip()
        ids_validos = ids[~ids.isin(["", "N/A"])]
        duplicate_supplier_id_row_count = int(
            ids_validos.duplicated(keep=False).sum()
        )
    else:
        duplicate_supplier_id_row_count = 0

    # Correos inválidos
    if "contact_email" in df.columns:
        emails = df["contact_email"].astype(str).str.strip()
        patron_email = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        validos = emails.str.fullmatch(patron_email, na=False)
        faltantes_email = (
            emails.eq("") | emails.str.upper().eq("N/A")
        )

        invalid_email_count = int((~validos & ~faltantes_email).sum())
    else:
        invalid_email_count = 0

    # Unidades numéricas que no son enteros positivos
    if "units" in df.columns:
        unidades = df["units"].astype(str).str.strip()
        faltantes_unidades = (
            unidades.eq("") | unidades.str.upper().eq("N/A")
        )

        valores_numericos = pd.to_numeric(
            unidades.where(~faltantes_unidades),
            errors="coerce"
        )

        invalid_unit_count = int(
            (
                ~faltantes_unidades
                & (
                    valores_numericos.isna()
                    | (valores_numericos <= 0)
                    | (valores_numericos % 1 != 0)
                )
            ).sum()
        )
    else:
        invalid_unit_count = 0

    # Valores distintos de país, conservando su escritura original
    if "country" in df.columns:
        country_values = sorted(df["country"].drop_duplicates().tolist())
    else:
        country_values = []

    # Construir el reporte
    reporte = {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "missing_required_columns": missing_required_columns,
        "unexpected_columns": unexpected_columns,
        "duplicate_row_count": duplicate_row_count,
        "duplicate_supplier_id_row_count": duplicate_supplier_id_row_count,
        "missing_value_count_by_column": missing_value_count_by_column,
        "invalid_email_count": invalid_email_count,
        "invalid_unit_count": invalid_unit_count,
        "country_values": country_values
    }

    # Guardar el reporte JSON
    ruta_reporte = carpeta_salida / "data_quality_report.json"

    with open(ruta_reporte, "w", encoding="utf-8") as archivo:
        json.dump(reporte, archivo, ensure_ascii=False, indent=2)

    return reporte

