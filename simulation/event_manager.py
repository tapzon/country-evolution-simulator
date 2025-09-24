"""
Module responsable de la gestion des événements dans la simulation.
Tous les événements sont définis dans ce fichier.
"""
import random
from typing import Dict, List, Any


class EventManager:

    def __init__(self, country_name: str):
        self.country_name = country_name
        self.events_data: List[Dict[str, Any]] = self._define_events()
        self.current_date = None
        self.used_events: List[int] = []

        # On démarre toujours par  COVID‑19 puis Vaccination
        self._startup_queue = [2, 3]

    def _define_events(self) -> List[Dict[str, Any]]:
        """
        Retourne la liste exhaustive des événements disponibles.
        Chaque événement possède :
        - id            : int
        - category      : str
        - title         : str
        - description   : str
        - choices       : List[Dict[id, text, effects]]
        """
        return [
            # --- 1 à 5 : ÉCONOMIE ------------------------------------------
            {
                "id": 1,
                "category": "ÉCONOMIE",
                "title": "Crise économique mondiale",
                "description": "Une récession mondiale frappe le pays. Quelle action immédiate ?",
                "choices": [
                    {
                        "id": 1,
                        "text": "Plan de relance massif",
                        "effects": {"gdp_monthly_growth": 0.6, "gov_spending": 60, "debt_gdp_ratio": 6},
                    },
                    {
                        "id": 2,
                        "text": "Austérité budgétaire",
                        "effects": {"gdp_monthly_growth": -0.6, "unemployment_rate": 1.2, "budget_deficit_percent": -1.5},
                    },
                    {
                        "id": 3,
                        "text": "Laisser faire le cycle",
                        "effects": {"gdp_monthly_growth": -1.2, "trust_in_government_percent": -8},
                    },
                ],
            },
            {
                "id": 2,
                "category": "SANTÉ",
                "title": "Pandémie de COVID‑19",
                "description": "Une pandémie mondiale démarre. Votre première décision ?",
                "choices": [
                    {
                        "id": 1,
                        "text": "Confinement total",
                        "effects": {"covid_cases": -2500, "covid_deaths": -300, "gdp_monthly_growth": -2.5},
                    },
                    {
                        "id": 2,
                        "text": "Mesures barrières souples",
                        "effects": {"covid_cases": -1200, "covid_deaths": -120, "gdp_monthly_growth": -0.8},
                    },
                    {
                        "id": 3,
                        "text": "Pas d'intervention",
                        "effects": {"covid_cases": 4000, "covid_deaths": 400, "trust_in_government_percent": -12},
                    },
                ],
            },
            {
                "id": 3,
                "category": "SANTÉ",
                "title": "Campagne nationale de vaccination",
                "description": "Les premiers vaccins sont disponibles.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Vaccination obligatoire et gratuite",
                        "effects": {"vaccination_rate": 45, "covid_cases": -6000, "gov_spending": 20},
                    },
                    {
                        "id": 2,
                        "text": "Vaccination sur volontariat",
                        "effects": {"vaccination_rate": 25, "covid_cases": -3500},
                    },
                    {
                        "id": 3,
                        "text": "Reporter pour plus d'études",
                        "effects": {"vaccination_rate": 0, "covid_cases": 2000, "trust_in_government_percent": -10},
                    },
                ],
            },
            {
                "id": 4,
                "category": "ENVIRONNEMENT",
                "title": "Transition énergétique",
                "description": "Objectif neutralité carbone : quel plan ?",
                "choices": [
                    {
                        "id": 1,
                        "text": "Investir 100 Mds $ dans le solaire & éolien",
                        "effects": {"renewable_energy_rate": 6, "co2_emissions": -0.6, "gov_spending": 40},
                    },
                    {
                        "id": 2,
                        "text": "Construire de nouvelles centrales gaz",
                        "effects": {"co2_emissions": 0.4, "gdp_monthly_growth": 0.3},
                    },
                    {
                        "id": 3,
                        "text": "Reporter la transition",
                        "effects": {"air_quality_index": 6, "trust_in_government_percent": -4},
                    },
                ],
            },
            {
                "id": 5,
                "category": "ÉCONOMIE",
                "title": "Découverte d'un gisement de gaz",
                "description": "Un immense gisement de gaz est découvert au large.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Exploiter immédiatement (public)",
                        "effects": {"gdp_monthly_growth": 0.8, "gov_spending": 25, "co2_emissions": 0.5},
                    },
                    {
                        "id": 2,
                        "text": "Concéder aux multinationales",
                        "effects": {"budget_deficit_percent": -0.7, "co2_emissions": 0.7},
                    },
                    {
                        "id": 3,
                        "text": "Geler pour privilégier le climat",
                        "effects": {"trust_in_government_percent": 4, "renewable_energy_rate": 1},
                    },
                ],
            },
            # --- 6 à 10 : SOCIAL / EMPLOI ------------------------------------
            {
                "id": 6,
                "category": "SOCIAL",
                "title": "Émeutes urbaines",
                "description": "Des émeutes éclatent dans plusieurs grandes villes.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Augmenter la présence policière",
                        "effects": {"crime_rate": -7, "police_force_size": 15, "trust_in_government_percent": -4},
                    },
                    {
                        "id": 2,
                        "text": "Lancer un grand dialogue national",
                        "effects": {"trust_in_government_percent": 6, "budget_deficit_percent": 0.4},
                    },
                    {
                        "id": 3,
                        "text": "Ignorer (laiss­er décanter)",
                        "effects": {"crime_rate": 5, "trust_in_government_percent": -6},
                    },
                ],
            },
            {
                "id": 7,
                "category": "EMPLOI/TRAVAIL",
                "title": "Réforme du travail",
                "description": "Faut‑il flexibiliser ou protéger davantage les salariés ?",
                "choices": [
                    {
                        "id": 1,
                        "text": "Assouplir le code du travail",
                        "effects": {"unemployment_rate": -1.2, "average_wage": -40},
                    },
                    {
                        "id": 2,
                        "text": "Renforcer les droits syndicaux",
                        "effects": {"average_wage": 80, "unemployment_rate": 0.6},
                    },
                    {
                        "id": 3,
                        "text": "Status quo",
                        "effects": {},
                    },
                ],
            },
            {
                "id": 8,
                "category": "SÉCURITÉ/DÉFENSE",
                "title": "Cyberattaque massive",
                "description": "Les infrastructures numériques sont attaquées.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Investir dans la cybersécurité",
                        "effects": {"gov_spending": 10, "trust_in_government_percent": 3},
                    },
                    {
                        "id": 2,
                        "text": "Blâmer un État étranger (sans agir)",
                        "effects": {"trust_in_government_percent": -5},
                    },
                    {
                        "id": 3,
                        "text": "Couper temporairement l'Internet national",
                        "effects": {"internet_penetration": -10, "gdp_monthly_growth": -1},
                    },
                ],
            },
            {
                "id": 9,
                "category": "TRANSPORT/INFRASTRUCTURE",
                "title": "Projet de train à grande vitesse",
                "description": "Un TGV national reliant les grandes villes est proposé.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Financer entièrement (public)",
                        "effects": {"infrastructure_investment": 80, "gov_spending": 45, "gdp_monthly_growth": 0.4},
                    },
                    {
                        "id": 2,
                        "text": "Partenariat public‑privé",
                        "effects": {"infrastructure_investment": 60, "budget_deficit_percent": 0.3},
                    },
                    {
                        "id": 3,
                        "text": "Abandonner le projet",
                        "effects": {"public_transport_usage": -3, "trust_in_government_percent": -3},
                    },
                ],
            },
            {
                "id": 10,
                "category": "ENVIRONNEMENT",
                "title": "Inondations exceptionnelles",
                "description": "Des crues historiques ravagent plusieurs régions.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Débloquer un fonds de reconstruction",
                        "effects": {"gov_spending": 30, "gdp_monthly_growth": -0.4},
                    },
                    {
                        "id": 2,
                        "text": "Lancer un plan climat long terme",
                        "effects": {"renewable_energy_rate": 2, "budget_deficit_percent": 0.5},
                    },
                    {
                        "id": 3,
                        "text": "Attendre l'aide internationale",
                        "effects": {"trust_in_government_percent": -3},
                    },
                ],
            },
            # --- 11 à 15 : POLITIQUE / CULTURE --------------------------------
            {
                "id": 11,
                "category": "INSTITUTIONS/JUSTICE",
                "title": "Scandale de corruption",
                "description": "Plusieurs ministres sont impliqués dans un scandale.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Démissions et enquête indépendante",
                        "effects": {"corruption_index": 6, "trust_in_government_percent": 4},
                    },
                    {
                        "id": 2,
                        "text": "Nier et protéger les ministres",
                        "effects": {"trust_in_government_percent": -8},
                    },
                    {
                        "id": 3,
                        "text": "Réformer le financement politique",
                        "effects": {"corruption_index": 3, "gov_spending": 5},
                    },
                ],
            },
            {
                "id": 12,
                "category": "ÉDUCATION",
                "title": "Réforme de l'éducation",
                "description": "Performance scolaire en baisse depuis 5 ans.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Augmenter le salaire des enseignants",
                        "effects": {"education_spending_gdp": 0.7, "literacy_rate": 0.4},
                    },
                    {
                        "id": 2,
                        "text": "Numériser les écoles",
                        "effects": {"internet_penetration": 3, "education_spending_gdp": 0.4},
                    },
                    {
                        "id": 3,
                        "text": "Réduire le contenu des programmes",
                        "effects": {"school_dropout_rate": -0.3},
                    },
                ],
            },
            {
                "id": 13,
                "category": "SOCIAL",
                "title": "Crise du logement",
                "description": "Les loyers explosent dans les grandes villes.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Contrôler les loyers",
                        "effects": {"homeless_rate": -0.4, "trust_in_government_percent": 3},
                    },
                    {
                        "id": 2,
                        "text": "Subventions à la construction privée",
                        "effects": {"gov_spending": 15, "gdp_monthly_growth": 0.2},
                    },
                    {
                        "id": 3,
                        "text": "Ne rien faire (laisser le marché)",
                        "effects": {"homeless_rate": 0.5, "trust_in_government_percent": -3},
                    },
                ],
            },
            {
                "id": 14,
                "category": "ÉCONOMIE",
                "title": "Pénurie mondiale de semi‑conducteurs",
                "description": "Les industries automobiles et high‑tech sont à l'arrêt.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Subventionner une fonderie nationale",
                        "effects": {"gov_spending": 25, "gdp_monthly_growth": 0.5},
                    },
                    {
                        "id": 2,
                        "text": "Prioriser l'importation pour l'auto",
                        "effects": {"imports_value": 10, "unemployment_rate": -0.3},
                    },
                    {
                        "id": 3,
                        "text": "Laisser les entreprises s'adapter",
                        "effects": {"gdp_monthly_growth": -0.4},
                    },
                ],
            },
            {
                "id": 15,
                "category": "INSTITUTIONS/JUSTICE",
                "title": "Référendum constitutionnel",
                "description": "Faut‑il réduire le nombre de mandats présidentiels ?",
                "choices": [
                    {
                        "id": 1,
                        "text": "Soutenir la réforme",
                        "effects": {"trust_in_government_percent": 5},
                    },
                    {
                        "id": 2,
                        "text": "S'y opposer",
                        "effects": {"trust_in_government_percent": -4},
                    },
                    {
                        "id": 3,
                        "text": "Reporter le scrutin",
                        "effects": {"trust_in_government_percent": -2},
                    },
                ],
            },
            # --- 16 à 20 : TOURISME / SANTÉ / ENV. ---------------------------
            {
                "id": 16,
                "category": "ÉCONOMIE",
                "title": "Boom touristique inattendu",
                "description": "Une série Netflix rend le pays populaire.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Investir dans les infrastructures touristiques",
                        "effects": {"gdp_monthly_growth": 0.7, "gov_spending": 10},
                    },
                    {
                        "id": 2,
                        "text": "Limiter le surtourisme",
                        "effects": {"air_quality_index": -4, "co2_emissions": -0.1},
                    },
                    {
                        "id": 3,
                        "text": "Ignorer le phénomène",
                        "effects": {},
                    },
                ],
            },
            {
                "id": 17,
                "category": "SANTÉ",
                "title": "Grève générale des personnels de santé",
                "description": "Les hôpitaux fonctionnent au ralenti.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Augmenter le budget santé",
                        "effects": {"health_expenditure_gdp": 0.6, "hospital_occupancy_rate": -5},
                    },
                    {
                        "id": 2,
                        "text": "Réquisitionner le personnel",
                        "effects": {"trust_in_government_percent": -6},
                    },
                    {
                        "id": 3,
                        "text": "Négocier sans hausse salariale",
                        "effects": {"hospital_occupancy_rate": -2},
                    },
                ],
            },
            {
                "id": 18,
                "category": "ENVIRONNEMENT",
                "title": "Marée noire",
                "description": "Un super‑pétrolier s'échoue sur les côtes.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Mobiliser une armée de bénévoles",
                        "effects": {"air_quality_index": -3, "gov_spending": 8},
                    },
                    {
                        "id": 2,
                        "text": "Facturer la compagnie pétrolière",
                        "effects": {"budget_deficit_percent": -0.3, "trust_in_government_percent": 4},
                    },
                    {
                        "id": 3,
                        "text": "Ne rien faire (marée se disperse)",
                        "effects": {"air_quality_index": 6, "trust_in_government_percent": -5},
                    },
                ],
            },
            {
                "id": 19,
                "category": "ÉNERGIE",
                "title": "Explosion d'une centrale électrique",
                "description": "Une vieille centrale au charbon explose.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Lancer un audit national des centrales",
                        "effects": {"gov_spending": 12, "air_quality_index": -4},
                    },
                    {
                        "id": 2,
                        "text": "Remplacer par une centrale gaz",
                        "effects": {"co2_emissions": 0.3, "gdp_monthly_growth": 0.2},
                    },
                    {
                        "id": 3,
                        "text": "Passer au renouvelable",
                        "effects": {"renewable_energy_rate": 2, "gov_spending": 18},
                    },
                ],
            },
            {
                "id": 20,
                "category": "ENVIRONNEMENT",
                "title": "Prime à l’achat de voitures électriques",
                "description": "Objectif : réduire les émissions des transports.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Prime de 5 000 $ par véhicule",
                        "effects": {"co2_emissions": -0.4, "gov_spending": 20},
                    },
                    {
                        "id": 2,
                        "text": "Prime réservée aux foyers modestes",
                        "effects": {"co2_emissions": -0.2, "gov_spending": 8},
                    },
                    {
                        "id": 3,
                        "text": "Pas de prime",
                        "effects": {},
                    },
                ],
            },
            # --- 21 à 25 : LONG TERME DÉMOGRAPHIE / SPORT ---------------------
            {
                "id": 21,
                "category": "SOCIAL",
                "title": "Vieillissement accéléré de la population",
                "description": "La part des +65 ans dépasse 25 %.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Relancer la natalité par des aides",
                        "effects": {"population_growth_rate": 0.3, "gov_spending": 10},
                    },
                    {
                        "id": 2,
                        "text": "Ouvrir l'immigration",
                        "effects": {"migration_balance": 1.5, "trust_in_government_percent": -2},
                    },
                    {
                        "id": 3,
                        "text": "Ne rien faire",
                        "effects": {},
                    },
                ],
            },
            {
                "id": 22,
                "category": "EMPLOI/TRAVAIL",
                "title": "Réforme des retraites",
                "description": "L'âge légal doit‑il être reculé ?",
                "choices": [
                    {
                        "id": 1,
                        "text": "Passer à 67 ans",
                        "effects": {"budget_deficit_percent": -0.6, "trust_in_government_percent": -6},
                    },
                    {
                        "id": 2,
                        "text": "Maintenir 62 ans",
                        "effects": {"budget_deficit_percent": 0.4},
                    },
                    {
                        "id": 3,
                        "text": "Système de retraite par points",
                        "effects": {"trust_in_government_percent": -2},
                    },
                ],
            },
            {
                "id": 23,
                "category": "ÉCONOMIE",
                "title": "Création d'une zone franche",
                "description": "Une grande zone sans taxe est proposée pour attirer des investisseurs.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Oui, 10 ans d'exonération",
                        "effects": {"gdp_monthly_growth": 0.6, "unemployment_rate": -0.5},
                    },
                    {
                        "id": 2,
                        "text": "Limité à 3 ans",
                        "effects": {"gdp_monthly_growth": 0.3},
                    },
                    {
                        "id": 3,
                        "text": "Refuser",
                        "effects": {},
                    },
                ],
            },
            {
                "id": 24,
                "category": "ÉCONOMIE",
                "title": "Organisation d'une Coupe du Monde",
                "description": "Le pays est candidat pour accueillir la Coupe du Monde de football.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Investir massivement pour l'obtenir",
                        "effects": {"gov_spending": 35, "gdp_monthly_growth": 0.4, "public_transport_usage": 4},
                    },
                    {
                        "id": 2,
                        "text": "Partage de l'organisation avec un voisin",
                        "effects": {"gov_spending": 15, "gdp_monthly_growth": 0.2},
                    },
                    {
                        "id": 3,
                        "text": "Retirer la candidature",
                        "effects": {"trust_in_government_percent": -3},
                    },
                ],
            },
            {
                "id": 25,
                "category": "SANTÉ",
                "title": "Découverte d'un vaccin contre le paludisme",
                "description": "Faut‑il financer une distribution massive en Afrique ?",
                "choices": [
                    {
                        "id": 1,
                        "text": "Oui (coopération internationale)",
                        "effects": {"gov_spending": 12, "trust_in_government_percent": 4},
                    },
                    {
                        "id": 2,
                        "text": "Limiter à un programme pilote",
                        "effects": {"gov_spending": 4},
                    },
                    {
                        "id": 3,
                        "text": "Pas notre priorité",
                        "effects": {"trust_in_government_percent": -2},
                    },
                ],
            },
            # --- 26 à 30 : AGRI / TECH / FINANCES ----------------------------
            {
                "id": 26,
                "category": "ÉCONOMIE",
                "title": "Sécheresse et perte de récoltes",
                "description": "La production agricole chute de 20 %.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Subventionner les agriculteurs",
                        "effects": {"gov_spending": 18, "gdp_monthly_growth": -0.2},
                    },
                    {
                        "id": 2,
                        "text": "Importer davantage",
                        "effects": {"imports_value": 12},
                    },
                    {
                        "id": 3,
                        "text": "Lancer un plan irrigation",
                        "effects": {"gov_spending": 25, "energy_consumption": 5},
                    },
                ],
            },
            {
                "id": 27,
                "category": "TECHNOLOGIE",
                "title": "Programme spatial national",
                "description": "Lancer un satellite d’observation de la Terre.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Financer 100 % public",
                        "effects": {"gov_spending": 30, "gdp_monthly_growth": 0.3},
                    },
                    {
                        "id": 2,
                        "text": "Partenariat avec le secteur privé",
                        "effects": {"gov_spending": 15},
                    },
                    {
                        "id": 3,
                        "text": "Annuler le projet",
                        "effects": {},
                    },
                ],
            },
            {
                "id": 28,
                "category": "ÉCONOMIE",
                "title": "Crise de la dette souveraine",
                "description": "Les marchés s'inquiètent de la dette publique.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Hausse d'impôts exceptionnelle",
                        "effects": {"budget_deficit_percent": -1.2, "trust_in_government_percent": -4},
                    },
                    {
                        "id": 2,
                        "text": "Plan de rigueur",
                        "effects": {"gdp_monthly_growth": -0.6, "debt_gdp_ratio": -3},
                    },
                    {
                        "id": 3,
                        "text": "Demander l'aide du FMI",
                        "effects": {"trust_in_government_percent": -5},
                    },
                ],
            },
            {
                "id": 29,
                "category": "SANTÉ",
                "title": "Épidémie de grippe aviaire",
                "description": "Le virus H5N1 se propage dans les élevages.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Abattage préventif massif",
                        "effects": {"gov_spending": 8, "energy_consumption": -1},
                    },
                    {
                        "id": 2,
                        "text": "Vaccination des volailles",
                        "effects": {"gov_spending": 5},
                    },
                    {
                        "id": 3,
                        "text": "Aucune mesure",
                        "effects": {"covid_cases": 300},
                    },
                ],
            },
            {
                "id": 30,
                "category": "SÉCURITÉ/DÉFENSE",
                "title": "Explosion de la cyber‑criminalité",
                "description": "Les ransomwares se multiplient.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Créer une agence cyber nationale",
                        "effects": {"gov_spending": 10, "crime_rate": -4},
                    },
                    {
                        "id": 2,
                        "text": "Sensibiliser les entreprises",
                        "effects": {"crime_rate": -2},
                    },
                    {
                        "id": 3,
                        "text": "Ignorer le problème",
                        "effects": {"crime_rate": 3},
                    },
                ],
            },
            # --- 31 à 35 : FIN / COMMERCE / CULTURE --------------------------
            {
                "id": 31,
                "category": "TECHNOLOGIE",
                "title": "Adoption de l'IA générative",
                "description": "L'administration envisage d'utiliser l'IA partout.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Automatiser 30 % des tâches publiques",
                        "effects": {"gov_spending": -10, "unemployment_rate": 0.8},
                    },
                    {
                        "id": 2,
                        "text": "Programme pilote limité",
                        "effects": {"gov_spending": -3},
                    },
                    {
                        "id": 3,
                        "text": "Refuser pour protéger l'emploi",
                        "effects": {"trust_in_government_percent": -2},
                    },
                ],
            },
            {
                "id": 32,
                "category": "ÉCONOMIE",
                "title": "Krach boursier",
                "description": "Les marchés perdent 25 % en deux semaines.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Sauvetage des banques",
                        "effects": {"gov_spending": 40, "gdp_monthly_growth": 0.3},
                    },
                    {
                        "id": 2,
                        "text": "Laisser le marché se corriger",
                        "effects": {"unemployment_rate": 1.5},
                    },
                    {
                        "id": 3,
                        "text": "Taxe exceptionnelle sur les transactions",
                        "effects": {"budget_deficit_percent": -0.4},
                    },
                ],
            },
            {
                "id": 33,
                "category": "ÉCONOMIE",
                "title": "Accord de libre‑échange régional",
                "description": "Un traité supprime 90 % des droits de douane.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Signé sans réserve",
                        "effects": {"exports_value": 12, "imports_value": 10},
                    },
                    {
                        "id": 2,
                        "text": "Négocier des clauses de sauvegarde",
                        "effects": {"exports_value": 6},
                    },
                    {
                        "id": 3,
                        "text": "Refuser l'accord",
                        "effects": {"trust_in_government_percent": -3},
                    },
                ],
            },
            {
                "id": 34,
                "category": "SÉCURITÉ/DÉFENSE",
                "title": "Piraterie maritime en hausse",
                "description": "Les exportations sont menacées sur les routes maritimes.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Envoyer la marine escorter les cargos",
                        "effects": {"military_expenditure_gdp": 0.2, "exports_value": 4},
                    },
                    {
                        "id": 2,
                        "text": "Assurer les cargaisons (coût privé)",
                        "effects": {"exports_value": 2},
                    },
                    {
                        "id": 3,
                        "text": "Changer de routes (plus longues)",
                        "effects": {"exports_value": 1, "imports_value": 1},
                    },
                ],
            },
            {
                "id": 35,
                "category": "SOCIAL",
                "title": "Festival culturel international",
                "description": "Le pays accueille un grand festival d'arts et de musique.",
                "choices": [
                    {
                        "id": 1,
                        "text": "Financer largement l'événement",
                        "effects": {"gov_spending": 8, "gdp_monthly_growth": 0.2, "trust_in_government_percent": 3},
                    },
                    {
                        "id": 2,
                        "text": "Co‑financement public‑privé",
                        "effects": {"gov_spending": 3, "gdp_monthly_growth": 0.1},
                    },
                    {
                        "id": 3,
                        "text": "Refuser (trop cher)",
                        "effects": {"trust_in_government_percent": -2},
                    },
                ],
            },
        ]

    # Interface
    def set_current_date(self, current_date):
        self.current_date = current_date

    def draw_random_event(self) -> Dict[str, Any]:
        # (Pour les événements) D'abord ceux de _startup_queue, puis au hasard.
        # Aucun événement n'est proposé 2 fois pendant une partie.
        # phase de démarrage (on commence par l'evenement covid pour que ça soit cohérent)
        if self._startup_queue:
            eid = self._startup_queue.pop(0)
            ev = next(e for e in self.events_data if e["id"] == eid)
            self.used_events.append(eid)
            return ev

        # événements restants
        remaining = [e for e in self.events_data if e["id"] not in self.used_events]
        if not remaining:
            raise ValueError("Tous les événements ont déjà été joués.")
        event = random.choice(remaining)
        self.used_events.append(event["id"])
        return event

    def apply_choice_effects(
        self, country_state: Dict[str, float], event: Dict[str, Any], choice_id: int
    ) -> Dict[str, float]:
        for choice in event["choices"]:
            if choice["id"] == choice_id:
                return choice["effects"]
        return {}
