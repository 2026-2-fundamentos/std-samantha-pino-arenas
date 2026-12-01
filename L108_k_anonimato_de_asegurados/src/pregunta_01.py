
import pandas as pd
import json
from pathlib import Path


def pregunta_01():

    # 1. Leer datos originales
    ruta_entrada = Path("data/insurance.csv.gz")

    df = pd.read_csv(
        ruta_entrada,
        compression="gzip"
    )

    # 2. Identificar cuasi-identificadores originales
    qi_originales = [
        "age",
        "sex",
        "bmi",
        "children",
        "region"
    ]

    # Calcular k original
    clases_originales = df.groupby(
        qi_originales,
        dropna=False
    ).size()

    original_k = int(clases_originales.min())

    # Registros únicos de su clase
    original_unique_records = int(
        clases_originales[clases_originales == 1].sum()
    )

    # 3. Crear variables generalizadas
    df["age_group"] = pd.cut(
        df["age"],
        bins=[17, 29, 39, 49, 64],
        labels=["18-29", "30-39", "40-49", "50-64"]
    )

    df["bmi_group"] = pd.cut(
        df["bmi"],
        bins=[float("-inf"), 18.5, 25, 30, float("inf")],
        labels=[
            "bajo peso",
            "normal",
            "sobrepeso",
            "obesidad"
        ],
        right=False
    )

    df["children_group"] = pd.cut(
        df["children"],
        bins=[-1, 0, 2, float("inf")],
        labels=["0", "1-2", "3+"]
    )

    # 4. Definir esquemas
    esquemas = {
        "with_children": [
            "age_group",
            "sex",
            "bmi_group",
            "children_group",
            "region"
        ],
        "without_children": [
            "age_group",
            "sex",
            "bmi_group",
            "region"
        ]
    }

    k = 5

    reporte_esquemas = {}
    resultados = {}

    # 5. Evaluar cada esquema
    for nombre, qi in esquemas.items():

        # Contar clases de equivalencia
        tamanos = df.groupby(
            qi,
            observed=True,
            dropna=False
        ).size()

        # Identificar clases con menos de k registros
        clases_pequenas = tamanos[tamanos < k]

        suppressed_records = int(
            clases_pequenas.sum()
        )

        # Identificar registros que pertenecen a clases publicables
        clases_validas = tamanos[tamanos >= k]

        mascara_publicados = df.set_index(qi).index.isin(
            clases_validas.index
        )

        publicados = df.loc[mascara_publicados].copy()

        # Calcular diversidad del atributo sensible
        grupos_publicados = publicados.groupby(
            qi,
            observed=True,
            dropna=False
        )["smoker"]

        clases_sin_diversidad = grupos_publicados.filter(
            lambda grupo: grupo.nunique() == 1
        )

        # Número de clases sin diversidad
        clases_sin_diversidad_count = int(
            grupos_publicados.nunique().eq(1).sum()
        )

        # Número de registros en clases sin diversidad
        registros_sin_diversidad = int(
            clases_sin_diversidad.shape[0]
        )

        # Guardar resultados
        reporte_esquemas[nombre] = {
            "quasi_identifiers": qi,
            "equivalence_classes": int(len(tamanos)),
            "k_before_suppression": int(tamanos.min()),
            "suppressed_records": suppressed_records,
            "published_records": int(len(publicados)),
            "published_classes": int(len(clases_validas)),
            "classes_without_smoker_diversity":
                clases_sin_diversidad_count,
            "records_without_smoker_diversity":
                registros_sin_diversidad
        }

        resultados[nombre] = publicados

    # 6. Seleccionar esquema que suprime menos registros
    selected_scheme = min(
        reporte_esquemas,
        key=lambda nombre: reporte_esquemas[nombre][
            "suppressed_records"
        ]
    )

    # 7. Obtener datos publicados
    df_publicado = resultados[selected_scheme]

    qi_seleccionados = esquemas[selected_scheme]

    columnas_publicacion = (
        qi_seleccionados + ["smoker", "charges"]
    )

    df_publicado = df_publicado[
        columnas_publicacion
    ].copy()

    # 8. Calcular indicadores originales
    mean_charges_original = float(
        df["charges"].mean()
    )

    smoker_rate_original = float(
        (df["smoker"] == "yes").mean()
    )

    # 9. Calcular indicadores publicados
    mean_charges_published = float(
        df_publicado["charges"].mean()
    )

    smoker_rate_published = float(
        (df_publicado["smoker"] == "yes").mean()
    )

    # 10. Construir reporte
    reporte = {
        "original_k": original_k,
        "original_unique_records": original_unique_records,
        "schemes": reporte_esquemas,
        "selected_scheme": selected_scheme,
        "mean_charges_original": mean_charges_original,
        "mean_charges_published": mean_charges_published,
        "smoker_rate_original": smoker_rate_original,
        "smoker_rate_published": smoker_rate_published
    }

    # 11. Crear carpeta de entrega
    ruta_salida = Path("submission")

    ruta_salida.mkdir(
        parents=True,
        exist_ok=True
    )

    # 12. Guardar reporte JSON
    with open(
        ruta_salida / "privacy_report.json",
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump(
            reporte,
            archivo,
            indent=4,
            ensure_ascii=False
        )

    # 13. Guardar datos publicados
    df_publicado.to_csv(
        ruta_salida / "insurance_published.csv",
        index=False
    )

    # 14. Retornar reporte
    return reporte

