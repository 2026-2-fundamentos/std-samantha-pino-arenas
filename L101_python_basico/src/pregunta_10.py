import csv
import gzip


def pregunta_10():
    """
    Para cada registro del archivo, en el mismo orden en que aparecen,
    retorne una tupla con la letra de la primera columna (`letter`), la
    cantidad de elementos de la cuarta columna (`codes`) y la cantidad de
    pares de la quinta columna (`metrics`). El resultado es una lista con una
    tupla por registro.

    Ejemplo del formato de la respuesta:

        [("E", 3, 5), ("A", 3, 4), ("B", 4, 4), ...]
    """
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8", newline="") as file:
        first_line = file.readline()
        delimiter = next(d for d in "\t;|," if d in first_line)
        file.seek(0)
        rows = list(csv.reader(file, delimiter=delimiter))

    # Omite el encabezado, si el archivo lo tiene
    if not rows[0][1].strip().isdigit():
        rows = rows[1:]

    return [
        (row[0], len(row[3].split(",")), len(row[4].split(",")))
        for row in rows
    ]


if __name__ == "__main__":
    print(pregunta_10())
