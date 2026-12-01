import csv
import gzip


def pregunta_05():
    """
    Para cada letra de la primera columna (`letter`), encuentre el valor
    máximo y el valor mínimo de la segunda columna (`value`). Retorne una lista
    de tuplas `(letra, máximo, mínimo)` ordenada alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 9, 2), ("B", 9, 1), ...]
    """
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8", newline="") as file:
        first_line = file.readline()
        delimiter = next(d for d in "\t;|," if d in first_line)
        file.seek(0)
        rows = list(csv.reader(file, delimiter=delimiter))

    # Omite el encabezado, si el archivo lo tiene
    if not rows[0][1].strip().isdigit():
        rows = rows[1:]

    valores = {}
    for row in rows:
        valores.setdefault(row[0], []).append(int(row[1]))

    return [
        (letra, max(numeros), min(numeros))
        for letra, numeros in sorted(valores.items())
    ]


if __name__ == "__main__":
    print(pregunta_05())
