"""
Module gérant les formules d'interaction entre les variables et leur mise à jour automatique.
"""
from typing import Dict, Any


class StatsUpdater:
    """
    Classe responsable de la mise à jour automatique des indicateurs
    en fonction de leurs interactions.
    """
    
    def __init__(self):
        """
        Initialise les paramètres du modèle d'interaction entre variables.
        """
        # Coefficients d'influence entre les variables
        self.influence_coefficients = {
            # ÉCONOMIE
            "gdp_monthly_growth": {
                "unemployment_rate": -0.03,       # ↑ chômage → ↓ PIB (production réduite)
                "inflation_rate": -0.02,          # Effet variable détaillé dans is_normal_inflation
                "trust_in_government_percent": 0.01, # ↑ confiance → ↑ consommation → ↑ PIB
                "interest_rate": -0.05,           # ↑ taux directeur → ↓ investissements → ↓ PIB
                "corruption_index": 0.02,         # ↑ faible corruption → ↑ efficacité → ↑ PIB
                "infrastructure_investment": 0.02 # ↑ infrastructure → ↑ productivité → ↑ PIB
            },
            "unemployment_rate": {
                "gdp_monthly_growth": -0.5,       # ↑ PIB → ↑ emplois → ↓ chômage
                "interest_rate": 0.1,             # ↑ taux directeur → ↓ investissements → ↑ chômage
                "education_spending_gdp": -0.05,  # ↑ éducation → ↑ compétences → ↓ chômage
                "inflation_rate": -0.03           # Relation de Phillips: ↑ inflation → ↓ chômage
            },
            "inflation_rate": {
                "gov_spending": 0.02,             # ↑ dépenses → ↑ demande → ↑ inflation
                "interest_rate": -0.2,            # ↑ taux directeur → ↓ consommation → ↓ inflation
                "unemployment_rate": -0.05,       # Relation de Phillips: ↑ chômage → ↓ inflation
                "imports_value": -0.03,           # ↑ importations → ↑ offre → ↓ inflation
                "money_supply": 0.1               # Non directement manipulé mais implicite
            },
            "interest_rate": {
                "inflation_rate": 0.2,            # Banques centrales: ↑ inflation → ↑ taux
                "unemployment_rate": -0.1,        # ↑ chômage → ↓ taux (stimulation)
                "gdp_monthly_growth": -0.15       # ↓ PIB → ↓ taux (stimulation)
            },
            "currency_exchange_usd": {
                "interest_rate": -0.2,            # ↑ taux → ↑ attractivité monnaie → ↑ change
                "inflation_rate": 0.3,            # ↑ inflation → ↓ valeur monnaie → ↓ change
                "exports_value": -0.05,           # ↑ exportations → ↑ demande monnaie → ↑ change
                "imports_value": 0.05             # ↑ importations → ↓ demande monnaie → ↓ change
            },
            "debt_gdp_ratio": {
                "budget_deficit_percent": 0.2,    # ↑ déficit → ↑ dette
                "gdp_monthly_growth": -0.3,       # ↑ PIB → ↓ ratio dette/PIB
                "interest_rate": 0.1              # ↑ taux → ↑ coût de la dette → ↑ dette
            },
            "budget_deficit_percent": {
                "gdp_monthly_growth": -0.3,       # ↑ PIB → ↑ recettes fiscales → ↓ déficit
                "gov_spending": 0.4,              # ↑ dépenses → ↑ déficit
                "tax_revenue": -0.4               # Implicite, non directement manipulé
            },
            "consumer_price_index": {
                "inflation_rate": 1.0             # Directement lié
            },
            
            # SOCIAL
            "trust_in_government_percent": {
                "gdp_monthly_growth": 1.5,        # ↑ PIB → ↑ prospérité → ↑ confiance
                "unemployment_rate": -0.8,        # ↑ chômage → ↓ confiance
                "corruption_index": -0.3,         # ↑ corruption → ↓ confiance
                "crime_rate": -0.2,               # ↑ crime → ↓ confiance
                "inflation_rate": -0.5            # ↑ inflation → ↓ pouvoir d'achat → ↓ confiance
            },
            "crime_rate": {
                "unemployment_rate": 0.3,         # ↑ chômage → ↑ précarité → ↑ crime
                "police_force_size": -0.15,       # ↑ police → ↓ crime (dissuasion)
                "education_spending_gdp": -0.1,   # ↑ éducation → ↓ crime (long terme)
                "income_inequality": 0.2,         # Implicite, non directement manipulé
                "gdp_monthly_growth": -0.1        # ↑ PIB → ↑ opportunités → ↓ crime
            },
            "migration_balance": {
                "gdp_monthly_growth": 0.3,        # ↑ PIB → ↑ attractivité → ↑ immigration
                "unemployment_rate": -0.3,        # ↑ chômage → ↓ opportunités → ↓ immigration
                "life_expectancy": 0.1            # ↑ qualité de vie → ↑ attractivité
            },
            "internet_penetration": {
                "gdp_monthly_growth": 0.05,       # ↑ PIB → ↑ capacité investissement
                "education_spending_gdp": 0.05    # ↑ éducation → ↑ adoption numérique
            },
            
            # SANTÉ
            "covid_cases": {
                "vaccination_rate": -0.5,         # ↑ vaccination → ↓ transmission → ↓ cas
                "hospital_occupancy_rate": 0.01,  # ↑ saturation → ↓ suivi → ↑ transmission
                "public_transport_usage": 0.1     # ↑ transports → ↑ proximité → ↑ transmission
            },
            "covid_deaths": {
                "covid_cases": 0.02,              # ↑ cas → ↑ décès (taux de létalité)
                "hospital_occupancy_rate": 0.05,  # ↑ saturation → ↓ soins → ↑ mortalité
                "vaccination_rate": -0.3,         # ↑ vaccination → ↓ formes graves → ↓ décès
                "hospital_beds_per_1000": -0.1    # ↑ capacité → ↑ soins → ↓ mortalité
            },
            "hospital_occupancy_rate": {
                "covid_cases": 0.01,              # ↑ cas → ↑ hospitalisations → ↑ occupation
                "health_expenditure_gdp": -0.2,   # ↑ dépenses → ↑ capacité → ↓ occupation
                "hospital_beds_per_1000": -0.3    # ↑ lits → ↓ taux d'occupation
            },
            "life_expectancy": {
                "health_expenditure_gdp": 0.05,   # ↑ dépenses → ↑ soins → ↑ longévité
                "gdp_monthly_growth": 0.02,       # ↑ PIB → ↑ niveau de vie → ↑ longévité
                "hospital_beds_per_1000": 0.01    # ↑ accès soins → ↑ longévité
            },
            
            # ENVIRONNEMENT
            "co2_emissions": {
                "gdp_monthly_growth": 0.2,        # ↑ production → ↑ émissions
                "renewable_energy_rate": -0.3,    # ↑ énergies renouvelables → ↓ émissions
                "public_transport_usage": -0.1    # ↑ transports collectifs → ↓ émissions
            },
            "air_quality_index": {
                "co2_emissions": 0.3,             # ↑ émissions → ↓ qualité de l'air
                "renewable_energy_rate": -0.2,    # ↑ énergies propres → ↑ qualité de l'air
                "forest_area_percent": -0.1       # ↑ forêts → ↑ qualité de l'air (absorption)
            },
            "renewable_energy_rate": {
                "gdp_monthly_growth": 0.05,       # ↑ PIB → ↑ capacité d'investissement
                "gov_spending": 0.1,              # ↑ dépenses → ↑ subventions → ↑ renouvelables
                "infrastructure_investment": 0.2  # ↑ infrastructures → ↑ réseaux énergétiques
            },
            
            # EMPLOI / TRAVAIL
            "employment_rate": {
                "gdp_monthly_growth": 0.5,        # ↑ PIB → ↑ création d'emplois
                "interest_rate": -0.1             # ↑ taux → ↓ investissements → ↓ emploi
            },
            "youth_unemployment_rate": {
                "unemployment_rate": 1.5,         # ↑ chômage général → ↑ chômage jeunes (plus vulnérables)
                "education_spending_gdp": -0.2    # ↑ éducation → ↑ compétences → ↓ chômage jeunes
            },
            "average_wage": {
                "gdp_monthly_growth": 0.3,        # ↑ PIB → ↑ productivité → ↑ salaires
                "unemployment_rate": -0.2,        # ↑ chômage → ↓ pouvoir négociation → ↓ salaires
                "inflation_rate": 0.5             # ↑ inflation → ↑ coût vie → ↑ salaires (ajustement)
            }
        }
    
    def is_normal_inflation(self, inflation_rate: float) -> bool:
        """
        Détermine si le taux d'inflation est dans une plage normale.
        Basé sur les théories économiques sur l'inflation optimale.
        
        Returns:
            True si l'inflation est normale, False sinon
        """
        return -1 <= inflation_rate <= 3  # Plage cible typique des banques centrales
    
    def update_country_stats(self, country_state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Met à jour les indicateurs du pays en fonction de leurs interactions.
        
        Returns:
            Dictionnaire des modifications à appliquer aux indicateurs
        """
        changes = {}
        
        # Appliquer les formules d'interaction pour chaque variable cible
        for target_var, influences in self.influence_coefficients.items():
            if target_var in country_state:
                # Calculer la somme des influences des autres variables
                influence_sum = 0
                for source_var, coefficient in influences.items():
                    if source_var in country_state:
                        # Adapter le coefficient si besoin (ex: inflation)
                        if source_var == "inflation_rate" and target_var == "gdp_monthly_growth":
                            coefficient = -0.01 if self.is_normal_inflation(country_state[source_var]) else -0.2
                        
                        influence_sum += country_state[source_var] * coefficient
                
                # Limiter l'impact pour éviter des changements trop brutaux
                # Basé sur des observations historiques des variations mensuelles
                max_changes = {
                    "gdp_monthly_growth": 0.8,          # Variation PIB mensuel max: ±0.8%
                    "unemployment_rate": 0.5,           # Variation chômage max: ±0.5%
                    "inflation_rate": 0.3,              # Variation inflation mensuelle max: ±0.3%
                    "trust_in_government_percent": 2.0, # Variation confiance max: ±2%
                    "interest_rate": 0.25,              # Variation taux directeur max: ±0.25%
                    "covid_cases": 50.0,                # Pour les grandes valeurs
                    "covid_deaths": 5.0,
                    "crime_rate": 1.0,
                    "currency_exchange_usd": 0.1        # Variation taux de change max: ±0.1
                }
                
                # Obtenir la limite pour cette variable ou utiliser la valeur par défaut
                max_change = max_changes.get(target_var, 1.0)
                
                # Limiter l'influence à la valeur max
                influence_sum = max(-max_change, min(influence_sum, max_change))
                
                # Stocker le changement à appliquer
                changes[target_var] = influence_sum
        
        # Appliquer des règles spécifiques
        self._apply_specific_rules(country_state, changes)
        
        return changes
    
    def _apply_specific_rules(self, country_state: Dict[str, Any], changes: Dict[str, float]) -> None:
        """
        Applique des règles spécifiques qui ne suivent pas le modèle général d'influence.
        Ces règles représentent des mécanismes économiques et sociaux plus complexes.
        """
        # Règle 1: Une forte inflation réduit le pouvoir d'achat
        # Basé sur la relation économique entre inflation et pouvoir d'achat réel
        if "inflation_rate" in country_state:
            inflation = country_state["inflation_rate"]
            if inflation > 3:
                # Impact sur salaire réel (cad + l'inflation est forte, + l'impact est négatif)
                wage_impact = -0.3 * inflation if inflation <= 10 else -0.5 * inflation
                changes["average_wage"] = changes.get("average_wage", 0) + wage_impact
        
        # Règle 2: La croissance du PIB affecte positivement les recettes fiscales
        # Basé sur l'élasticité des recettes fiscales par rapport au PIB
        if "gdp_monthly_growth" in country_state and country_state["gdp_monthly_growth"] > 0:
            budget_effect = country_state["gdp_monthly_growth"] * 0.3  # élasticité qu'on retrouve généralement entre ~1.2-1.5
            changes["budget_deficit_percent"] = changes.get("budget_deficit_percent", 0) - budget_effect
        
        # Règle 3: L'évolution démographique
        # Modèle de croissance démographique
        if "population_growth_rate" in country_state and "population_total" in country_state:
            # La population augmente en fonction du taux de croissance
            pop_change = country_state["population_total"] * (country_state["population_growth_rate"] / 1200)
            changes["population_total"] = changes.get("population_total", 0) + pop_change
        
        # Règle 4: Le taux d'occupation des hôpitaux affecte la mortalité COVID
        # Basé sur les observations de saturation hospitalière durant la pandémie
        if ("hospital_occupancy_rate" in country_state and 
            "covid_deaths" in country_state and 
            "covid_cases" in country_state):
            occupancy = country_state["hospital_occupancy_rate"]
            cases = country_state["covid_cases"]
            
            # Fonction non-linéaire: impact faible jusqu'à 75% puis exponentiel
            if occupancy > 75:
                # Calculer un facteur de surmortalité qui augmente exponentiellement
                severity_factor = 0.005 * (occupancy - 75)**2 / 100
                additional_deaths = cases * severity_factor
                changes["covid_deaths"] = changes.get("covid_deaths", 0) + additional_deaths
        
        # Règle 5: La vaccination réduit les cas et décès COVID
        # Basé sur les études d'efficacité vaccinale
        if "vaccination_rate" in country_state:
            vax_rate = country_state["vaccination_rate"]
            if vax_rate > 0:
                # Efficacité qui augmente mais avec rendements décroissants
                # Modèle logistique simplifié
                vax_effect = (vax_rate / 100) * (0.7 + 0.2 * (vax_rate / 100))
                
                if "covid_cases" in country_state:
                    covid_reduction = country_state["covid_cases"] * vax_effect * 0.08
                    changes["covid_cases"] = changes.get("covid_cases", 0) - covid_reduction
                
                if "covid_deaths" in country_state:
                    # Vaccination plus efficace contre les décès que contre l'infection
                    death_reduction = country_state["covid_deaths"] * vax_effect * 0.15
                    changes["covid_deaths"] = changes.get("covid_deaths", 0) - death_reduction
        
        # Règle 6: Effet du déficit budgétaire sur la dette publique
        # Relation comptable fondamentale
        if "budget_deficit_percent" in country_state and "debt_gdp_ratio" in country_state:
            deficit = country_state["budget_deficit_percent"]
            # Effet mensuel (déficit annuel / 12)
            debt_increase = deficit / 12
            changes["debt_gdp_ratio"] = changes.get("debt_gdp_ratio", 0) + debt_increase
        
        # Règle 7: Investissements en infrastructure et PIB (effet retardé)
        # Représente les effets multiplicateurs à moyen terme
        if "infrastructure_investment" in country_state:
            investment = country_state["infrastructure_investment"]
            # Petit effet immédiat, représentant le début du retour sur investissement
            gdp_effect = investment * 0.001
            changes["gdp_monthly_growth"] = changes.get("gdp_monthly_growth", 0) + gdp_effect
        
        # Règle 8: Réduction des émissions CO2 avec l'augmentation des énergies renouvelables
        # Relation environnementale directe
        if "renewable_energy_rate" in country_state and "co2_emissions" in country_state:
            renewables = country_state["renewable_energy_rate"]
            # Plus la part de renouvelables augmente, plus les émissions baissent
            emission_reduction = renewables * 0.005
            changes["co2_emissions"] = changes.get("co2_emissions", 0) - emission_reduction