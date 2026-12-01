
import pandas as pd
from pathlib import Path

def pregunta_01():

    divisiones = ["train", "test"]

    carpeta_datos = Path("data")
    carpeta_salida = Path("submission")

    carpeta_salida.mkdir(parents=True, exist_ok=True)

    for division in divisiones:

        registros = []

        carpeta_division = carpeta_datos / division

        for carpeta_sentimiento in sorted(carpeta_division.iterdir()):

            if carpeta_sentimiento.is_dir():

                sentimiento = carpeta_sentimiento.name

                archivos = sorted(carpeta_sentimiento.glob("*.txt"))

                for archivo in archivos:

                    frase = archivo.read_text(encoding="utf-8").strip()

                    registros.append({
                        "phrase": frase,
                        "target": sentimiento
                    })

        df = pd.DataFrame(registros, columns=["phrase", "target"])

        ruta_salida = carpeta_salida / f"{division}_dataset.csv"

        df.to_csv(ruta_salida, index=False)
        
