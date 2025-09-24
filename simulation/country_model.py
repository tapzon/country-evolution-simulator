"""
Module représentant le modèle d'un pays et son état au cours de la simulation.
"""
import pandas as pd
from datetime import datetime, timedelta
import os
from typing import Dict, Any, List, Optional


class CountryModel:
    """
    Classe représentant l'état d'un pays à un moment donné de la simulation.
    Gère le chargement des données initiales et l'évolution des indicateurs.
    """
    
    def __init__(self, country_name: str):
        """
        Initialise un pays avec ses données de janvier 2020.
        
        Args:
            country_name: Nom du pays à simuler
        """
        self.country_name = country_name
        self.current_date = datetime(2020, 1, 1)  # Date de début: janvier 2020
        self.end_date = datetime(2024, 12, 31)    # Date de fin: décembre 2024
        
        # Chargement des données initiales du pays
        self.initial_data = self._load_initial_data()
        
        # Dictionnaire qui stockera tous les états mensuels du pays
        self.monthly_states = {}
        
        # État actuel du pays (copie des données initiales)
        self.current_state = self.initial_data.copy()
        
        # Sauvegarde de l'état initial
        self.save_current_state()
    
    def _load_initial_data(self) -> Dict[str, float]:
        """
        Charge les données initiales du pays depuis le fichier Excel.
        Format : indicateurs en lignes, pays en colonnes.
        
        Returns:
            Dictionnaire des indicateurs du pays avec leurs valeurs initiales
        """
        try:
            # Le chemin vers le fichier contenant tous les pays
            file_path = os.path.join('data', '2020_pays_data_v3.xlsx')
            
            # Chargement du fichier Excel - les indicateurs sont en lignes
            df = pd.read_excel(file_path, index_col=0)
            
            # Afficher les données chargées pour le débogage
            print("=== Données chargées depuis le fichier Excel ===")
            print(f"Nombre d'indicateurs: {len(df)}")
            print(f"Pays disponibles: {df.columns.tolist()}")
            print("===========================")
            
            # Vérifier si le pays existe dans le fichier (insensible à la casse)
            country_found = False
            country_column = None
            
            # Imprimer tous les pays pour le débogage
            print(f"Recherche du pays '{self.country_name}' parmi les colonnes:")
            for col in df.columns:
                print(f"- '{col}' (en minuscules: '{col.lower()}')")
                if col.lower() == self.country_name.lower():
                    country_found = True
                    country_column = col
                    break
            
            if not country_found:
                print(f"Pays '{self.country_name}' non trouvé dans le fichier. Utilisation des valeurs par défaut.")
                return self._get_default_values()
            
            print(f"Pays trouvé: '{country_column}'")
            
            # Obtenir les données du pays spécifié (série)
            country_data_series = df[country_column]
            
            # Afficher les données du pays spécifique
            print(f"=== Données pour {country_column} ===")
            for idx, value in country_data_series.items():
                print(f"{idx}: {value}")
            print("===========================")
            
            # Convertir en dictionnaire avec les bons noms d'indicateurs
            country_data = {}
            
            # Mapping des noms d'indicateurs anglais vers les noms standardisés
            indicator_mapping = {
                "Monthly GDP growth (%)": "gdp_monthly_growth",
                "Inflation rate (%)": "inflation_rate",
                "Unemployment rate (%)": "unemployment_rate",
                "Consumer Price Index": "consumer_price_index",
                "Key interest rate (%)": "interest_rate",
                "USD exchange rate (2020 average)": "currency_exchange_usd",
                "Imports (USD billion)": "imports_value",
                "Exports (USD billion)": "exports_value",
                "Public spending (USD billion)": "gov_spending",
                "Budget deficit (% of GDP)": "budget_deficit_percent",
                "Debt to GDP ratio (%)": "debt_gdp_ratio",
                "Total population": "population_total",
                "population_growth_rate (%)": "population_growth_rate",
                "migration_balance (‰)": "migration_balance",
                "crime_rate (/100k hab.)": "crime_rate",
                "homeless_rate (/10k hab.)": "homeless_rate",
                "suicide_rate (/100k hab.)": "suicide_rate",
                "internet_penetration (%)": "internet_penetration",
                "hospital_occupancy_rate (%)": "hospital_occupancy_rate",
                "covid_cases (total)": "covid_cases",
                "covid_deaths (total)": "covid_deaths",
                "vaccination_rate (%)": "vaccination_rate",
                "Health expenditure (% GDP)": "health_expenditure_gdp",
                "Life expectancy": "life_expectancy",
                "infant_mortality_rate (‰)": "infant_mortality_rate",
                "hospital_beds_per_1000": "hospital_beds_per_1000",
                "CO2 emissions (t/hab)": "co2_emissions",
                "air_quality_index (AQI moyen)": "air_quality_index",
                "energy_consumption (GWh)": "energy_consumption",
                "renewable_energy_rate (%)": "renewable_energy_rate",
                "forest_area_percent (%)": "forest_area_percent",
                "employment_rate (%)": "employment_rate",
                "youth_unemployment_rate (%)": "youth_unemployment_rate",
                "average_wage (USD/month)": "average_wage",
                "part_time_rate (%)": "part_time_rate",
                "working_hours_average (heures)": "working_hours_average",
                "military_expenditure_gdp (%)": "military_expenditure_gdp",
                "police_force_size (/100k hab.)": "police_force_size",
                "public_transport_usage (%)": "public_transport_usage",
                "road_quality_index (0–10)": "road_quality_index",
                "infrastructure_investment (Mds $)": "infrastructure_investment",
                "literacy_rate (%)": "literacy_rate",
                "education_spending_gdp (%)": "education_spending_gdp",
                "school_dropout_rate (%)": "school_dropout_rate",
                "trust_in_government_percent (%)": "trust_in_government_percent",
                "corruption_index (0-100)": "corruption_index"
            }
            
            # Convertir les valeurs en nombres
            for indicator, value in country_data_series.items():
                # Obtenir le nom standardisé de l'indicateur
                std_indicator = indicator_mapping.get(indicator)
                
                if std_indicator:
                    # Convertir les valeurs en nombres
                    try:
                        if isinstance(value, str):
                            # Nettoyer la chaîne (enlever les virgules, espaces)
                            value = value.replace(',', '').replace(' ', '')
                            value = float(value)
                        elif pd.isna(value):  # Gérer les valeurs NaN
                            value = 0.0
                        country_data[std_indicator] = value
                    except (ValueError, TypeError) as e:
                        print(f"Erreur de conversion pour {indicator}: {value} - {e}")
                        # Utiliser une valeur par défaut en cas d'erreur
                        country_data[std_indicator] = 0.0
            
            # Ajouter des valeurs par défaut pour les indicateurs manquants
            default_values = self._get_default_values()
            for key in default_values:
                if key not in country_data:
                    country_data[key] = default_values[key]
            
            return country_data
            
        except Exception as e:
            # En cas d'erreur, on affiche un message et on retourne un dictionnaire vide
            print(f"Erreur lors du chargement des données pour {self.country_name}: {e}")
            # On peut retourner des valeurs par défaut si nécessaire
            return self._get_default_values()
    
    def _get_default_values(self) -> Dict[str, float]:
        """
        Retourne des valeurs par défaut pour un pays fictif.
        Utilisé en cas d'absence de données réelles.
        
        Returns:
            Dictionnaire avec des valeurs par défaut pour tous les indicateurs
        """
        # Création d'un dictionnaire avec des valeurs par défaut pour tous les indicateurs
        default_values = {
            # ÉCONOMIE
            "gdp_monthly_growth": 0.2,
            "inflation_rate": 2.0,
            "unemployment_rate": 5.0,
            "consumer_price_index": 100.0,
            "interest_rate": 1.0,
            "currency_exchange_usd": 1.0,
            "imports_value": 1000.0,
            "exports_value": 1000.0,
            "gov_spending": 500.0,
            "debt_gdp_ratio": 60.0,
            "budget_deficit_percent": 3.0,
            
            # SOCIAL
            "population_total": 10000000,
            "population_growth_rate": 0.1,
            "migration_balance": 0,
            "crime_rate": 50.0,
            "homeless_rate": 0.1,
            "suicide_rate": 10.0,
            "internet_penetration": 80.0,
            
            # SANTÉ
            "hospital_occupancy_rate": 70.0,
            "covid_cases": 0,
            "covid_deaths": 0,
            "vaccination_rate": 0.0,
            "health_expenditure_gdp": 7.0,
            "life_expectancy": 80.0,
            "infant_mortality_rate": 5.0,
            "hospital_beds_per_1000": 3.0,
            
            # ENVIRONNEMENT
            "co2_emissions": 5.0,
            "air_quality_index": 50.0,
            "energy_consumption": 1000.0,
            "renewable_energy_rate": 20.0,
            "forest_area_percent": 30.0,
            
            # EMPLOI / TRAVAIL
            "employment_rate": 95.0,
            "youth_unemployment_rate": 10.0,
            "average_wage": 2000.0,
            "part_time_rate": 20.0,
            "working_hours_average": 40.0,
            
            # SÉCURITÉ / DÉFENSE
            "military_expenditure_gdp": 2.0,
            "police_force_size": 300.0,
            
            # TRANSPORT / INFRASTRUCTURE
            "public_transport_usage": 30.0,
            "road_quality_index": 7.0,
            "infrastructure_investment": 100.0,
            
            # ÉDUCATION
            "literacy_rate": 98.0,
            "education_spending_gdp": 5.0,
            "school_dropout_rate": 5.0,
            
            # INSTITUTIONS / JUSTICE
            "corruption_index": 70.0,
            "trust_in_government_percent": 50.0,
        }
        
        return default_values
    
    def update_indicators(self, changes: Dict[str, float]) -> None:
        """
        Met à jour les indicateurs du pays en fonction des changements spécifiés.
        
        Args:
            changes: Dictionnaire des indicateurs à modifier avec leurs valeurs de modification
        """
        for indicator, change in changes.items():
            if indicator in self.current_state:
                # Applique le changement à l'indicateur
                self.current_state[indicator] += change
                
                # Validation des valeurs (pour éviter les valeurs négatives ou hors limites)
                self._validate_indicator(indicator)
    
    def _validate_indicator(self, indicator: str) -> None:
        """
        Vérifie que les valeurs des indicateurs restent dans des limites réalistes.
        
        Args:
            indicator: Nom de l'indicateur à valider
        """
        # Définition des limites pour certains indicateurs
        limits = {
            "unemployment_rate": (0, 100),  # Entre 0% et 100%
            "inflation_rate": (-10, 1000),  # Entre -10% et 1000%
            "population_growth_rate": (-5, 5),  # Entre -5% et 5%
            "vaccination_rate": (0, 100),  # Entre 0% et 100%
            "renewable_energy_rate": (0, 100),  # Entre 0% et 100%
            "corruption_index": (0, 100),  # Entre 0 et 100
            "trust_in_government_percent": (0, 100),  # Entre 0% et 100%
            "literacy_rate": (0, 100),  # Entre 0% et 100%
        }
        
        # Limites par défaut pour les autres indicateurs
        default_low = 0  # Pas de valeur négative par défaut
        
        if indicator in limits:
            low, high = limits[indicator]
            self.current_state[indicator] = max(low, min(self.current_state[indicator], high))
        else:
            # Pour les autres indicateurs, on empêche juste les valeurs négatives
            # (sauf pour certains indicateurs spécifiques)
            if indicator not in ["budget_deficit_percent", "migration_balance", "gdp_monthly_growth"]:
                self.current_state[indicator] = max(default_low, self.current_state[indicator])
    
    def advance_time(self) -> bool:
        """
        Avance la date de simulation de 2 mois.
        
        Returns:
            bool: True si la simulation continue, False si on a atteint la fin
        """
        # Calculer le nouveau mois et année (avance de 2 mois)
        new_month = self.current_date.month + 2
        new_year = self.current_date.year
        
        # Gérer le cas où on dépasse décembre
        if new_month > 12:
            new_month -= 12
            new_year += 1
        
        # Définir le premier jour du nouveau mois
        self.current_date = datetime(new_year, new_month, 1)
        
        # Vérifier si on a dépassé la date de fin
        if self.current_date > self.end_date:
            return False
        
        return True
    
    def save_current_state(self) -> None:
        """
        Sauvegarde l'état actuel du pays dans l'historique des états mensuels.
        """
        # Créer une copie de l'état actuel pour le stocker
        state_copy = self.current_state.copy()
        
        # Ajouter la date à l'état
        date_str = self.current_date.strftime('%Y-%m-%d')
        
        # Stocker l'état dans le dictionnaire des états mensuels
        self.monthly_states[date_str] = state_copy
    
    def get_all_states(self) -> Dict[str, Dict[str, float]]:
        """
        Retourne tous les états mensuels du pays.
        
        Returns:
            Dictionnaire des états mensuels indexé par date
        """
        return self.monthly_states
    
    def get_current_state(self) -> Dict[str, float]:
        """
        Retourne l'état actuel du pays.
        
        Returns:
            Dictionnaire de l'état actuel du pays
        """
        return self.current_state
    
    def get_indicators_by_category(self) -> Dict[str, List[str]]:
        """
        Retourne les indicateurs groupés par catégorie.
        
        Returns:
            Dictionnaire des catégories avec leurs indicateurs
        """
        categories = {
            "ÉCONOMIE": [
                "gdp_monthly_growth", "inflation_rate", "unemployment_rate", 
                "consumer_price_index", "interest_rate", "currency_exchange_usd", 
                "imports_value", "exports_value", "gov_spending", 
                "debt_gdp_ratio", "budget_deficit_percent"
            ],
            "SOCIAL": [
                "population_total", "population_growth_rate", "migration_balance", 
                "crime_rate", "homeless_rate", "suicide_rate", "internet_penetration"
            ],
            "SANTÉ": [
                "hospital_occupancy_rate", "covid_cases", "covid_deaths", 
                "vaccination_rate", "health_expenditure_gdp", "life_expectancy", 
                "infant_mortality_rate", "hospital_beds_per_1000"
            ],
            "ENVIRONNEMENT": [
                "co2_emissions", "air_quality_index", "energy_consumption", 
                "renewable_energy_rate", "forest_area_percent"
            ],
            "EMPLOI/TRAVAIL": [
                "employment_rate", "youth_unemployment_rate", "average_wage", 
                "part_time_rate", "working_hours_average"
            ],
            "SÉCURITÉ/DÉFENSE": [
                "military_expenditure_gdp", "police_force_size"
            ],
            "TRANSPORT/INFRASTRUCTURE": [
                "public_transport_usage", "road_quality_index", "infrastructure_investment"
            ],
            "ÉDUCATION": [
                "literacy_rate", "education_spending_gdp", "school_dropout_rate"
            ],
            "INSTITUTIONS/JUSTICE": [
                "corruption_index", "trust_in_government_percent"
            ]
        }
        
        return categories