"""
Module de comparaison entre la simulation et la réalité (2024).
"""
from __future__ import annotations

from datetime import datetime, date
from typing import Dict, List
import os
import re
import warnings

import pandas as pd


def _clean_numeric(raw: str | float | int | None) -> float:
    """Transforme au mieux les raw en float. (car certains données dans l'excel étaient inutilisables dans leur forme)

    En résumé, ce qu'on fait :
    - Si raw est déjà numérique → float(raw).
    - Si raw est une chaîne → on enlève les séparateurs d’unités / milliers / espaces /
      % et on remplace la virgule décimale par un point.
    - Si raw ressemble à une date (YYYY-MM-DD),
      on tente quand même d’en extraire un nombre. Dans 99 % des cas,
      ces dates proviennent d’une mauvaise détection d’Excel. On prend alors le
      jour du mois comme valeur MAIS Si l’analyse échoue → 0.0.
    """

    if raw is None:
        return 0.0
    if isinstance(raw, (int, float)):
        return float(raw)

    if isinstance(raw, (datetime, date)):
        # On prend le jour comme proxy (c'est arbitraire mais au moins on obtient un float pour matcher avec ce qu'on utilise au final).
        return float(raw.day)

    raw_str: str = str(raw).strip()

    # Date ISO
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw_str):
        try:
            _d = datetime.strptime(raw_str, "%Y-%m-%d")
            return float(_d.day)
        except Exception:
            return 0.0

    # Enlever espace, virgule, % etc
    cleaned = (
        raw_str.replace(" ", "")
        .replace("\u202f", "")
        .replace(",", "")
        .replace("%", "")
    )

    try:
        return float(cleaned)
    except Exception:
        warnings.warn(f"Impossible de convertir '{raw_str}' en float. Valeur mise à 0.0")
        return 0.0
    
_indicator_mapping: Dict[str, str] = {
    # -------- ECONOMIE ---------
    "Monthly GDP growth (%)": "gdp_monthly_growth",
    "gdp_monthly_growth (%)": "gdp_monthly_growth",

    "Key interest rate (%)": "interest_rate",
    "interest_rate (%)": "interest_rate",

    "USD exchange rate (2020 average)": "currency_exchange_usd",
    "currency_exchange_usd": "currency_exchange_usd",

    "Imports (USD billion)": "imports_value",
    "imports_value (billion USD)": "imports_value",

    "Exports (USD billion)": "exports_value",
    "exports_value (billion USD)": "exports_value",

    "Public spending (USD billion)": "gov_spending",
    "gov_spending (billion USD)": "gov_spending",

    "Budget deficit (% of GDP)": "budget_deficit_percent",
    "budget_deficit_percent (%)": "budget_deficit_percent",

    "Debt to GDP ratio (%)": "debt_gdp_ratio",

    # -------- SOCIAL -----------
    "population_growth_rate (%)": "population_growth_rate",
    "migration_balance (per 1,000)": "migration_balance",
    "crime_rate (per 100,000 people)": "crime_rate",
    "homeless_rate (per 10,000 people)": "homeless_rate",
    "suicide_rate (per 100,000 people)": "suicide_rate",
    "internet_penetration (%)": "internet_penetration",

    # -------- SANTÉ ------------
    "hospital_occupancy_rate (%)": "hospital_occupancy_rate",
    "covid_cases (total)": "covid_cases",
    "covid_deaths (total)": "covid_deaths",
    "vaccination_rate (%)": "vaccination_rate",
    "infant_mortality_rate (per 1,000 births)": "infant_mortality_rate",
    "hospital_beds_per_1000": "hospital_beds_per_1000",

    # -------- ENVIRONNEMENT ----
    "air_quality_index (AQI)": "air_quality_index",
    "energy_consumption (TWh)": "energy_consumption",
    "renewable_energy_rate (%)": "renewable_energy_rate",
    "forest_area_percent (%)": "forest_area_percent",

    # -------- EMPLOI / TRAVAIL -
    "employment_rate (%)": "employment_rate",
    "youth_unemployment_rate (%)": "youth_unemployment_rate",
    "average_wage (USD/month)": "average_wage",
    "part_time_rate (%)": "part_time_rate",
    "working_hours_average (weekly)": "working_hours_average",

    # -------- SÉCURITÉ / DÉFENSE
    "military_expenditure_gdp (%)": "military_expenditure_gdp",
    "police_force_size (per 100,000 people)": "police_force_size",

    # -------- TRANSPORT / INFRA
    "public_transport_usage (%)": "public_transport_usage",
    "road_quality_index (0–10)": "road_quality_index",
    "infrastructure_investment (billion USD)": "infrastructure_investment",

    # -------- EDUCATION --------
    "literacy_rate (%)": "literacy_rate",
    "education_spending_gdp (%)": "education_spending_gdp",
    "school_dropout_rate (%)": "school_dropout_rate",

    # -------- INSTITUTIONS -----
    "trust_in_government_percent (%)": "trust_in_government_percent",
    "corruption_index (0-100)": "corruption_index",

    # Autres clés directes (2020)
    "Consumer Price Index": "consumer_price_index",
    "Total population": "population_total",
    "Unemployment rate (%)": "unemployment_rate",
    "Life expectancy": "life_expectancy",
    "Health expenditure (% GDP)": "health_expenditure_gdp",
}

def load_reality_data_2024(country_name: str) -> Dict[str, float]:
    # 1) Localisation du bon fichier (plusieurs versions des données ont été utilisés durant la mise en place complète du jeu)

    for suffix in ("v3", "v2", "v1", ""):
        file_path = os.path.join("data", f"2024_pays_data_{suffix}.xlsx" if suffix else "2024_pays_data.xlsx")
        if os.path.exists(file_path):
            break
    else:
        raise FileNotFoundError("Aucun fichier 2024_pays_data_*.xlsx trouvé dans ./data")

    print(f"[DEBUG] Lecture des données 2024 depuis : {file_path}")
    # 2) Lecture du fichier (tout en str)
    df = pd.read_excel(file_path, index_col=0, dtype=str, engine="openpyxl")

    # 3) Trouver la colonne pays
    # Nettoyer les espaces accidentels 
    country_name = country_name.strip()

    country_col = None
    for col in df.columns:
        if col.lower() == country_name.lower():
            country_col = col
            break

    if country_col is None:
        raise ValueError(f"Le pays '{country_name}' n'est pas présent dans {file_path}")


    series = df[country_col]

    # ---------------------------------------------------------------------
    # 4) Conversion via mapping
    # ---------------------------------------------------------------------
    reality: Dict[str, float] = {}

    for excel_label, raw_val in series.items():
        std_name = _indicator_mapping.get(excel_label)
        if std_name is None:
            # Si l'indicateur n'est pas mappé, on trace un warning (une seule fois par label)
            warnings.warn(f"[MAPPING] Indicateur non pris en charge: '{excel_label}'. Ajoutez-le dans _indicator_mapping si nécessaire.")
            continue

        value = _clean_numeric(raw_val)
        reality[std_name] = value

    print("[DEBUG] Indicateurs convertis:", reality.keys())
    return reality


# Catégories (les mêmes que dans CountryModel)

def get_indicators_by_category() -> Dict[str, List[str]]:
    return {
        "ÉCONOMIE": [
            "gdp_monthly_growth", "inflation_rate", "unemployment_rate",
            "consumer_price_index", "interest_rate", "currency_exchange_usd",
            "imports_value", "exports_value", "gov_spending",
            "debt_gdp_ratio", "budget_deficit_percent",
        ],
        "SOCIAL": [
            "population_total", "population_growth_rate", "migration_balance",
            "crime_rate", "homeless_rate", "suicide_rate", "internet_penetration",
        ],
        "SANTÉ": [
            "hospital_occupancy_rate", "covid_cases", "covid_deaths",
            "vaccination_rate", "health_expenditure_gdp", "life_expectancy",
            "infant_mortality_rate", "hospital_beds_per_1000",
        ],
        "EMPLOI/TRAVAIL": [
            "employment_rate", "youth_unemployment_rate", "average_wage",
            "part_time_rate", "working_hours_average",
        ],
    }
