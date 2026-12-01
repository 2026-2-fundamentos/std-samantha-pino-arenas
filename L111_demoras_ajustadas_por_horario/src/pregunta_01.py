
from pathlib import Path

import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame]:

    # Rutas
    base_dir = Path(__file__).resolve().parents[1]
    data_path = base_dir / "data" / "flights_by_carrier_day_hour.csv.gz"
    output_dir = base_dir / "submission"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Leer datos
    df = pd.read_csv(data_path, compression="gzip")

    # 1. Calcular tasas nacionales por hora
    hourly_delay_rates = (
        df.groupby("scheduled_departure_hour", as_index=False)
        .agg(
            operated_flights=("operated_flights", "sum"),
            delayed_departure_15_flights=(
                "delayed_departure_15_flights", "sum"
            )
        )
    )

    hourly_delay_rates["delay_rate"] = (
        hourly_delay_rates["delayed_departure_15_flights"]
        / hourly_delay_rates["operated_flights"]
    )

    # Asegurar que estén las 24 horas
    hours = pd.DataFrame({
        "scheduled_departure_hour": range(24)
    })

    hourly_delay_rates = hours.merge(
        hourly_delay_rates,
        on="scheduled_departure_hour",
        how="left"
    )

    # 2. Calcular vuelos y demoras por aerolínea y hora
    carrier_hourly = (
        df.groupby(
            ["reporting_airline", "scheduled_departure_hour"],
            as_index=False
        )
        .agg(
            operated_flights=("operated_flights", "sum"),
            delayed_departure_15_flights=(
                "delayed_departure_15_flights", "sum"
            )
        )
    )

    # Incorporar tasa nacional por hora
    carrier_hourly = carrier_hourly.merge(
        hourly_delay_rates[
            ["scheduled_departure_hour", "delay_rate"]
        ],
        on="scheduled_departure_hour",
        how="left"
    )

    # Demoras esperadas
    carrier_hourly["expected_delayed_flights"] = (
        carrier_hourly["operated_flights"]
        * carrier_hourly["delay_rate"]
    )

    # 3. Consolidar resultados por aerolínea
    carrier_adjusted_delays = (
        carrier_hourly.groupby("reporting_airline", as_index=False)
        .agg(
            operated_flights=("operated_flights", "sum"),
            delayed_departure_15_flights=(
                "delayed_departure_15_flights", "sum"
            ),
            expected_delayed_flights=(
                "expected_delayed_flights", "sum"
            )
        )
    )

    # Tasa de demora sin ajustar
    carrier_adjusted_delays["delay_rate"] = (
        carrier_adjusted_delays["delayed_departure_15_flights"]
        / carrier_adjusted_delays["operated_flights"]
    )

    # Relación entre demoras observadas y esperadas
    carrier_adjusted_delays["observed_to_expected_ratio"] = (
        carrier_adjusted_delays["delayed_departure_15_flights"]
        / carrier_adjusted_delays["expected_delayed_flights"]
    )

    # Filtrar aerolíneas con al menos 100.000 vuelos
    carrier_adjusted_delays = carrier_adjusted_delays[
        carrier_adjusted_delays["operated_flights"] >= 100000
    ].copy()

    # Ranking sin ajustar: 1 es la peor
    carrier_adjusted_delays["crude_rank"] = (
        carrier_adjusted_delays["delay_rate"]
        .rank(method="min", ascending=False)
        .astype(int)
    )

    # Ranking ajustado: 1 es la peor
    carrier_adjusted_delays["adjusted_rank"] = (
        carrier_adjusted_delays["observed_to_expected_ratio"]
        .rank(method="min", ascending=False)
        .astype(int)
    )

    # Ordenar por ranking ajustado
    carrier_adjusted_delays = (
        carrier_adjusted_delays
        .sort_values("adjusted_rank")
        .reset_index(drop=True)
    )

    # Orden de columnas
    hourly_delay_rates = hourly_delay_rates[[
        "scheduled_departure_hour",
        "operated_flights",
        "delayed_departure_15_flights",
        "delay_rate"
    ]]

    carrier_adjusted_delays = carrier_adjusted_delays[[
        "reporting_airline",
        "operated_flights",
        "delayed_departure_15_flights",
        "delay_rate",
        "expected_delayed_flights",
        "observed_to_expected_ratio",
        "crude_rank",
        "adjusted_rank"
    ]]

    # Guardar archivos
    hourly_delay_rates.to_csv(
        output_dir / "hourly_delay_rates.csv",
        index=False
    )

    carrier_adjusted_delays.to_csv(
        output_dir / "carrier_adjusted_delays.csv",
        index=False
    )

    return hourly_delay_rates, carrier_adjusted_delays
