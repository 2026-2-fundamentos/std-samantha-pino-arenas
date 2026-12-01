
from pathlib import Path

import numpy as np
import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Analiza los tiempos de respuesta de PQRS por canal, año
    y día de entrada.
    """

    # Rutas
    base_dir = Path(__file__).resolve().parents[1]
    data_dir = base_dir / "data"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Leer archivos
    web = pd.read_csv(
        data_dir / "historical_requests_web.csv.gz",
        compression="gzip"
    )

    letter = pd.read_csv(
        data_dir / "historical_requests_letter.csv.gz",
        compression="gzip"
    )

    # Eliminar filas idénticas dentro de cada canal
    web = web.drop_duplicates().copy()
    letter = letter.drop_duplicates().copy()

    # Identificar canales
    web["channel"] = "web"
    letter["channel"] = "letter"

    # Unificar información
    df = pd.concat([letter, web], ignore_index=True)

    # Convertir fechas
    df["in_date"] = pd.to_datetime(
        df["in_date"],
        errors="coerce"
    )

    df["out_date"] = pd.to_datetime(
        df["out_date"],
        errors="coerce"
    )

    # Eliminar registros sin fecha de entrada
    df = df.dropna(subset=["in_date"]).copy()

    # Año de entrada
    df["year"] = df["in_date"].dt.year

    # Identificar solicitudes respondidas
    df["answered"] = df["out_date"].notna()

    # Días calendario de respuesta
    df["calendar_days"] = (
        df["out_date"] - df["in_date"]
    ).dt.days

    # Días hábiles posteriores a la entrada,
    # incluyendo la fecha de respuesta.
    df["business_days"] = np.nan

    answered_mask = df["answered"]

    df.loc[answered_mask, "business_days"] = [
        np.busday_count(
            np.datetime64(entry, "D") + np.timedelta64(1, "D"),
            np.datetime64(response, "D") + np.timedelta64(1, "D")
        )
        for entry, response in zip(
            df.loc[answered_mask, "in_date"],
            df.loc[answered_mask, "out_date"]
        )
    ]

    # Cumplimiento: máximo 15 días hábiles.
    # Las solicitudes pendientes no cumplen.
    df["on_time"] = (
        df["answered"]
        & (df["business_days"] <= 15)
        & (df["business_days"] >= 0)
    )

    # 1. Resumen por canal
    channel_summary = (
        df.groupby("channel")
        .agg(
            requests=("channel", "size"),
            answered=("answered", "sum"),
            pending=("answered", lambda x: (~x).sum()),
            median_business_days=("business_days", "median"),
            on_time_rate=("on_time", "mean")
        )
        .reset_index()
        .sort_values("channel")
        .reset_index(drop=True)
    )

    channel_summary = channel_summary[[
        "channel",
        "requests",
        "answered",
        "pending",
        "median_business_days",
        "on_time_rate"
    ]]

    # 2. Resumen por año y canal
    yearly_summary = (
        df.groupby(["year", "channel"])
        .agg(
            requests=("channel", "size"),
            pending=("answered", lambda x: (~x).sum()),
            on_time_rate=("on_time", "mean")
        )
        .reset_index()
        .sort_values(["year", "channel"])
        .reset_index(drop=True)
    )

    yearly_summary = yearly_summary[[
        "year",
        "channel",
        "requests",
        "pending",
        "on_time_rate"
    ]]

    # 3. Resumen por día de entrada, ambos canales juntos
    entry_day_summary = (
        df.groupby("day_name")
        .agg(
            requests=("day_name", "size"),
            median_calendar_days=("calendar_days", "median"),
            median_business_days=("business_days", "median")
        )
        .reset_index()
    )

    # Orden de lunes a domingo
    day_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ]

    entry_day_summary["day_name"] = pd.Categorical(
        entry_day_summary["day_name"],
        categories=day_order,
        ordered=True
    )

    entry_day_summary = (
        entry_day_summary
        .sort_values("day_name")
        .reset_index(drop=True)
    )

    entry_day_summary["day_name"] = (
        entry_day_summary["day_name"].astype(str)
    )

    entry_day_summary = entry_day_summary[[
        "day_name",
        "requests",
        "median_calendar_days",
        "median_business_days"
    ]]

    # Guardar archivos CSV sin índice
    channel_summary.to_csv(
        output_dir / "channel_summary.csv",
        index=False
    )

    yearly_summary.to_csv(
        output_dir / "yearly_summary.csv",
        index=False
    )

    entry_day_summary.to_csv(
        output_dir / "entry_day_summary.csv",
        index=False
    )

    return (
        channel_summary,
        yearly_summary,
        entry_day_summary
    )
