
import pandas as pd
from pathlib import Path
import glob


def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:

    # 1. Buscar los diez archivos comprimidos
    archivos = sorted(
        glob.glob("data/bank-marketing-campaing-*.csv.gz")
    )

    # 2. Leer y unir todos los archivos
    lista_datos = []

    for archivo in archivos:
        df_temp = pd.read_csv(
            archivo,
            compression="gzip"
        )
        lista_datos.append(df_temp)

    df = pd.concat(
        lista_datos,
        ignore_index=True
    )

    # 3. Crear tabla de clientes
    client = df[
        [
            "client_id",
            "age",
            "job",
            "marital",
            "education",
            "credit_default",
            "mortgage"
        ]
    ].copy()

    # Limpiar job
    client["job"] = (
        client["job"]
        .str.replace(".", "", regex=False)
        .str.replace("-", "_", regex=False)
    )

    # Limpiar education
    client["education"] = (
        client["education"]
        .str.replace(".", "_", regex=False)
    )

    client["education"] = client["education"].replace(
        "unknown",
        pd.NA
    )

    # Convertir credit_default y mortgage a binarios
    client["credit_default"] = (
        client["credit_default"] == "yes"
    ).astype(int)

    client["mortgage"] = (
        client["mortgage"] == "yes"
    ).astype(int)

    # Eliminar duplicados de clientes
    client = client.drop_duplicates(
        subset=["client_id"]
    ).reset_index(drop=True)

    # 4. Crear tabla de campañas
    campaign = df[
        [
            "client_id",
            "number_contacts",
            "contact_duration",
            "previous_campaign_contacts",
            "previous_outcome",
            "campaign_outcome",
            "month",
            "day"
        ]
    ].copy()

    # Convertir resultados a valores binarios
    campaign["previous_outcome"] = (
        campaign["previous_outcome"] == "success"
    ).astype(int)

    campaign["campaign_outcome"] = (
        campaign["campaign_outcome"] == "yes"
    ).astype(int)

    # Construir fecha de último contacto
    meses = {
        "jan": "01",
        "feb": "02",
        "mar": "03",
        "apr": "04",
        "may": "05",
        "jun": "06",
        "jul": "07",
        "aug": "08",
        "sep": "09",
        "oct": "10",
        "nov": "11",
        "dec": "12"
    }

    campaign["month"] = (
        campaign["month"].astype(str).str.lower().str.strip()
    )

    campaign["last_contact_date"] = pd.to_datetime(
        "2022-" + campaign["month"].map(meses)
        + "-" + campaign["day"].astype(str).str.zfill(2),
        format="%Y-%m-%d",
        errors="coerce"
    ).dt.strftime("%Y-%m-%d")

    campaign = campaign.drop(
        columns=["month", "day"]
    )

    campaign = campaign[
        [
            "client_id",
            "number_contacts",
            "contact_duration",
            "previous_campaign_contacts",
            "previous_outcome",
            "campaign_outcome",
            "last_contact_date"
        ]
    ]

    campaign = campaign.reset_index(drop=True)

    # 5. Crear tabla de contexto económico
    economics = df[
        [
            "client_id",
            "cons_price_idx",
            "euribor_three_months"
        ]
    ].copy()

    economics = economics.reset_index(drop=True)

    # 6. Guardar las tres tablas
    ruta_salida = Path("submission")
    ruta_salida.mkdir(
        parents=True,
        exist_ok=True
    )

    client.to_csv(
        ruta_salida / "client.csv",
        index=False
    )

    campaign.to_csv(
        ruta_salida / "campaign.csv",
        index=False
    )

    economics.to_csv(
        ruta_salida / "economics.csv",
        index=False
    )

    # 7. Retornar las tres tablas
    return client, campaign, economics


