
from pathlib import Path

import numpy as np
import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Analiza la rentabilidad de las ventas y genera tres archivos CSV:
    profitability_summary.csv, discount_summary.csv y priority_segments.csv.
    """

    # Rutas de los archivos
    base_dir = Path(__file__).resolve().parents[1]
    data_path = base_dir / "data" / "superstore_orders.csv.gz"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Leer archivo: separador ; y coma decimal
    df = pd.read_csv(
        data_path,
        compression="gzip",
        sep=";",
        decimal=","
    )

    # Columnas necesarias
    required_columns = [
        "Order ID",
        "Sales",
        "Profit",
        "Discount",
        "Customer Segment",
        "Product Category"
    ]

    df = df[required_columns].copy()

    # Identificar líneas con pérdida
    df["is_loss"] = df["Profit"] < 0
    df["loss_amount"] = (-df["Profit"]).clip(lower=0)

    # Clasificar rangos de descuento
    conditions = [
        df["Discount"] == 0,
        (df["Discount"] > 0) & (df["Discount"] <= 0.05),
        (df["Discount"] > 0.05) & (df["Discount"] <= 0.10)
    ]

    choices = ["0%", "1%-5%", "6%-10%"]

    df["discount_band"] = np.select(
        conditions,
        choices,
        default="más de 10%"
    )

    band_order = ["0%", "1%-5%", "6%-10%", "más de 10%"]

    # Función para calcular indicadores de rentabilidad
    def calculate_metrics(data):
        sales = data["Sales"].sum()
        profit = data["Profit"].sum()
        lines = len(data)
        loss_lines = data["is_loss"].sum()

        return {
            "lines": lines,
            "sales": sales,
            "profit": profit,
            "profit_margin": profit / sales if sales != 0 else np.nan,
            "loss_line_rate": loss_lines / lines if lines > 0 else 0,
            "lost_profit": data["loss_amount"].sum()
        }

    # 1. Resumen general de rentabilidad
    general = calculate_metrics(df)

    profitability_summary = pd.DataFrame([{
        "lines": general["lines"],
        "orders": df["Order ID"].nunique(),
        "sales": general["sales"],
        "profit": general["profit"],
        "profit_margin": general["profit_margin"],
        "loss_lines": df["is_loss"].sum(),
        "loss_line_rate": general["loss_line_rate"],
        "lost_profit": general["lost_profit"]
    }])

    # 2. Resumen por rango de descuento
    discount_rows = []

    for band in band_order:
        group = df[df["discount_band"] == band]
        metrics = calculate_metrics(group)

        discount_rows.append({
            "discount_band": band,
            "lines": metrics["lines"],
            "sales": metrics["sales"],
            "profit": metrics["profit"],
            "profit_margin": metrics["profit_margin"],
            "loss_line_rate": metrics["loss_line_rate"],
            "lost_profit": metrics["lost_profit"]
        })

    discount_summary = pd.DataFrame(discount_rows)

    # 3. Segmentos prioritarios por segmento y categoría
    grouped_rows = []

    for (segment, category), group in df.groupby(
        ["Customer Segment", "Product Category"]
    ):
        metrics = calculate_metrics(group)

        grouped_rows.append({
            "Customer Segment": segment,
            "Product Category": category,
            "lines": metrics["lines"],
            "sales": metrics["sales"],
            "profit": metrics["profit"],
            "profit_margin": metrics["profit_margin"],
            "lost_profit": metrics["lost_profit"]
        })

    grouped = pd.DataFrame(grouped_rows)

    # Filtrar grupos con al menos 100 líneas
    priority_segments = grouped[
        grouped["lines"] >= 100
    ].copy()

    # Ordenar por pérdidas y seleccionar los cinco primeros
    priority_segments = (
        priority_segments
        .sort_values("lost_profit", ascending=False)
        .head(5)
        .reset_index(drop=True)
    )

    priority_segments = priority_segments[[
        "Customer Segment",
        "Product Category",
        "lines",
        "sales",
        "profit",
        "profit_margin",
        "lost_profit"
    ]]

    # Guardar los archivos CSV sin índice
    profitability_summary.to_csv(
        output_dir / "profitability_summary.csv",
        index=False
    )

    discount_summary.to_csv(
        output_dir / "discount_summary.csv",
        index=False
    )

    priority_segments.to_csv(
        output_dir / "priority_segments.csv",
        index=False
    )

    # Retornar las tres tablas en el orden solicitado
    return (
        profitability_summary,
        discount_summary,
        priority_segments
    )

