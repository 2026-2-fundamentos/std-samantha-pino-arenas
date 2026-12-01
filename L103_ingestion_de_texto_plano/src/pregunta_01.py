
import pandas as pd
import re

def pregunta_01():

    with open("data/clusters_report.txt", "r", encoding="utf-8") as archivo:
        lineas = archivo.readlines()

    datos = []
    cluster_actual = None

    for linea in lineas:

        coincidencia = re.match(
            r"^\s*(\d+)\s+(\d+)\s+([\d,]+)\s*%\s*(.*)",
            linea
        )

        if coincidencia:

            if cluster_actual is not None:
                datos.append(cluster_actual)

            cluster = int(coincidencia.group(1))
            cantidad = int(coincidencia.group(2))
            porcentaje = float(coincidencia.group(3).replace(",", "."))

            palabras = coincidencia.group(4).strip()
            palabras = re.sub(r"\s+", " ", palabras)

            cluster_actual = {
                "cluster": cluster,
                "cantidad_de_palabras_clave": cantidad,
                "porcentaje_de_palabras_clave": porcentaje,
                "principales_palabras_clave": palabras
            }

        elif cluster_actual is not None:

            palabras = linea.strip()
            palabras = re.sub(r"\s+", " ", palabras)

            if palabras:
                cluster_actual["principales_palabras_clave"] += " " + palabras

    if cluster_actual is not None:
        datos.append(cluster_actual)

    df = pd.DataFrame(datos)

    df["principales_palabras_clave"] = (
        df["principales_palabras_clave"]
        .str.replace(r",\s*", ", ", regex=True)
        .str.replace(r"\.\s*$", "", regex=True)
        .str.strip()
    )

    return df
