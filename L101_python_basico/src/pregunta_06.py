import csv
import gzip


def pregunta_06():
    """
    La quinta columna (`metrics`) contiene pares `clave:valor` separados por
    comas. Para cada clave, encuentre el valor mínimo y el valor máximo que
    aparecen en todo el archivo. Retorne una lista de tuplas
    `(clave, mínimo, máximo)` ordenada alfabéticamente por la clave.

    Observe que el orden es mínimo y luego máximo, al contrario de la
    pregunta 5.

    Ejemplo del formato de la respuesta:

        [("aaa", 1, 9), ("bbb", 1, 9), ...]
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
        for par in row[4].split(","):
            clave, valor = par.split(":")
            valores.setdefault(clave, []).append(int(valor))

    return [
        (clave, min(numeros), max(numeros))
        for clave, numeros in sorted(valores.items())
    ]


if __name__ == "__main__":
    print(pregunta_06())
