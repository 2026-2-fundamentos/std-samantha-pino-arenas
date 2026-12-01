import pandas as pd

def pregunta_13():
    """
    Combine las tablas data/tbl0.tsv y data/tbl2.tsv usando c0.
    Luego sume c5b para cada categoría de c1.
    """

    tbl0 = pd.read_csv("data/tbl0.tsv", sep="\t")
    tbl2 = pd.read_csv("data/tbl2.tsv", sep="\t")

    combinado = pd.merge(tbl0, tbl2, on="c0")

    resultado = (
        combinado.groupby("c1")["c5b"]
        .sum()
        .sort_index()
    )

    return resultado