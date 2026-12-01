import csv
import gzip
from collections import Counter


def pregunta_12():
    """
    Para cada letra de la primera columna (`letter`), sume todos los valores
    numéricos de los pares `clave:valor` de la quinta columna (`metrics`).
    Retorne un diccionario `{letra: suma}` con las letras en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"A": 177, "B": 187, "C": 114, ...}
    """
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8", newline="") as file:
        first_line = file.readline()
        delimiter = next(d for d in "\t;|," if d in first_line)
        file.seek(0)
        rows = list(csv.reader(file, delimiter=delimiter))

    # Omite el encabezado, si el archivo lo tiene
    if not rows[0][1].strip().isdigit():
        rows = rows[1:]

    sumas = Counter()
    for row in rows:
        for par in row[4].split(","):
            sumas[row[0]] += int(par.split(":")[1])

    return dict(sorted(sumas.items()))


if __name__ == "__main__":
    print(pregunta_12())
