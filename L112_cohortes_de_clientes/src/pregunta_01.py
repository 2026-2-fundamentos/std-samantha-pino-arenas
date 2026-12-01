
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


def build_cohort_analysis() -> pd.DataFrame:
    """
    Calcula la retención mensual de clientes por cohorte
    y genera un CSV y un mapa de calor.
    """

    # Rutas
    base_dir = Path(__file__).resolve().parents[1]
    data_path = base_dir / "data" / "sales.csv.gz"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Leer datos
    df = pd.read_csv(data_path, compression="gzip")

    # Preparar fechas y clientes
    df["OrderDate"] = pd.to_datetime(df["OrderDate"], errors="coerce")
    df = df.dropna(subset=["CustomerID", "OrderDate"]).copy()

    # Convertir fechas al período mensual
    df["order_month"] = df["OrderDate"].dt.to_period("M")

    # Identificar el mes de primera compra de cada cliente
    first_purchase = (
        df.groupby("CustomerID")["order_month"]
        .min()
        .rename("cohort_month")
    )

    df = df.join(first_purchase, on="CustomerID")

    # Calcular meses transcurridos desde la primera compra
    df["period_index"] = (
        (df["order_month"].dt.year - df["cohort_month"].dt.year) * 12
        + df["order_month"].dt.month
        - df["cohort_month"].dt.month
    )

    # Contar clientes activos por cohorte y período
    cohort_data = (
        df.groupby(["cohort_month", "period_index"])["CustomerID"]
        .nunique()
        .reset_index(name="active_customers")
    )

    # Calcular tamaño de cada cohorte
    cohort_sizes = (
        cohort_data[cohort_data["period_index"] == 0]
        [["cohort_month", "active_customers"]]
        .rename(columns={"active_customers": "cohort_size"})
    )

    # Incorporar tamaño y calcular retención
    cohort_retention = cohort_data.merge(
        cohort_sizes,
        on="cohort_month",
        how="left"
    )

    cohort_retention["retention_rate"] = (
        cohort_retention["active_customers"]
        / cohort_retention["cohort_size"]
    )

    # Formatear y ordenar columnas
    cohort_retention["cohort_month"] = (
        cohort_retention["cohort_month"].astype(str)
    )

    cohort_retention = (
        cohort_retention[[
            "cohort_month",
            "period_index",
            "active_customers",
            "cohort_size",
            "retention_rate"
        ]]
        .sort_values(["cohort_month", "period_index"])
        .reset_index(drop=True)
    )

    # Guardar CSV
    cohort_retention.to_csv(
        output_dir / "cohort_retention.csv",
        index=False
    )

    # Crear matriz para el mapa de calor
    retention_matrix = cohort_retention.pivot(
        index="cohort_month",
        columns="period_index",
        values="retention_rate"
    )

    # Completar con ceros los períodos observables sin compras.
    # Los períodos posteriores al último mes disponible quedan vacíos.
    all_months = pd.period_range(
        start=df["order_month"].min(),
        end=df["order_month"].max(),
        freq="M"
    )

    cohort_months = sorted(
        df["cohort_month"].astype(str).unique()
    )

    max_period = max(
        (
            all_months[-1].year - pd.Period(month, freq="M").year
        ) * 12
        + all_months[-1].month
        - pd.Period(month, freq="M").month
        for month in cohort_months
    )

    periods = list(range(max_period + 1))

    heatmap_data = pd.DataFrame(
        np.nan,
        index=cohort_months,
        columns=periods
    )

    for cohort_month in cohort_months:
        cohort_period = pd.Period(cohort_month, freq="M")

        observable_periods = (
            (all_months[-1].year - cohort_period.year) * 12
            + all_months[-1].month
            - cohort_period.month
        )

        heatmap_data.loc[cohort_month, :observable_periods] = 0

    for _, row in cohort_retention.iterrows():
        heatmap_data.loc[
            row["cohort_month"],
            int(row["period_index"])
        ] = row["retention_rate"]

    # Dibujar mapa de calor
    fig, ax = plt.subplots(
        figsize=(
            max(10, len(periods) * 0.65),
            max(6, len(cohort_months) * 0.45)
        )
    )

    masked_data = np.ma.masked_invalid(
        heatmap_data.to_numpy(dtype=float)
    )

    cmap = plt.cm.YlGnBu.copy()
    cmap.set_bad(color="white")

    image = ax.imshow(
        masked_data,
        aspect="auto",
        cmap=cmap,
        vmin=0,
        vmax=1
    )

    # Etiquetas de ejes
    ax.set_xticks(range(len(periods)))
    ax.set_xticklabels(periods)
    ax.set_yticks(range(len(cohort_months)))
    ax.set_yticklabels(cohort_months)

    ax.set_xlabel("Períodos desde la primera compra")
    ax.set_ylabel("Cohorte de primera compra")
    ax.set_title("Retención mensual de clientes por cohorte")

    # Mostrar porcentajes en las celdas observables
    for i in range(len(cohort_months)):
        for j in range(len(periods)):
            value = heatmap_data.iloc[i, j]

            if pd.notna(value):
                ax.text(
                    j,
                    i,
                    f"{value:.0%}",
                    ha="center",
                    va="center",
                    fontsize=7,
                    color="black"
                )

    colorbar = fig.colorbar(image, ax=ax)
    colorbar.set_label("Tasa de retención")

    fig.tight_layout()

    # Guardar imagen
    fig.savefig(
        output_dir / "cohort_retention_heatmap.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)

    return cohort_retention

