import csv
import gzip
from collections import Counter


def pregunta_02():
    """
    Cuente cuántos registros hay para cada letra de la primera columna
    (`letter`). Retorne una lista de tuplas `(letra, cantidad)` ordenada
    alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 8), ("B", 7), ("C", 5), ...]
    """
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8", newline="") as file:
        first_line = file.readline()
        delimiter = next(d for d in "\t;|," if d in first_line)
        file.seek(0)
        rows = list(csv.reader(file, delimiter=delimiter))

    # Omite el encabezado, si el archivo lo tiene
    if not rows[0][1].strip().isdigit():
        rows = rows[1:]

    conteo = Counter(row[0] for row in rows)

    return sorted(conteo.items())


if __name__ == "__main__":
    print(pregunta_02())
