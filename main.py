"""
Point d'entrée principal du simulateur d'évolution d'un pays.
Interface utilisateur avec Streamlit.
"""
import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime
import random
from typing import Dict, List, Any, Optional

# Imports de la simulation
from simulation.game_engine import GameEngine

# === Nouveaux imports pour la comparaison et la visualisation ===
# Assure-toi d'avoir un fichier analysis/comparator.py contenant load_reality_data_2024() et get_indicators_by_category()
# ainsi qu'un fichier analysis/visualizer.py contenant plot_category_comparison() ou équivalent.
from analysis.comparator import load_reality_data_2024, get_indicators_by_category as get_analysis_categories


def load_available_countries() -> List[str]:
    """
    Charge la liste des pays disponibles dans le fichier Excel.
    
    Returns:
        Liste des noms de pays disponibles
    """
    try:
        # Chemin du fichier contenant tous les pays
        file_path = os.path.join('data', '2020_pays_data_v3.xlsx')
        
        # Vérifier si le fichier existe
        if not os.path.exists(file_path):
            # Créer quelques pays par défaut si le fichier n'existe pas
            return ["France", "Germany", "United States", "Japan", "Brazil"]
        
        # Charger le fichier Excel avec les indicateurs en lignes et les pays en colonnes
        df = pd.read_excel(file_path, index_col=0)
        
        # Extraire la liste des pays (les noms des colonnes)
        countries = df.columns.tolist()
        
        # Exclure la première colonne si c'est "Indicator"
        if len(countries) > 0 and countries[0].lower() == "indicator":
            countries = countries[1:]
        
        return countries
    except Exception as e:
        st.error(f"Erreur lors du chargement des pays: {e}")
        return ["France", "Germany", "United States", "Japan", "Brazil"]


def format_indicator_name(indicator: str) -> str:
    """
    Formate le nom d'un indicateur pour l'affichage.
    
    Args:
        indicator: Nom de l'indicateur en format snake_case
    
    Returns:
        Nom formaté pour l'affichage
    """
    name = indicator.replace('_', ' ')
    name = name.capitalize()
    return name


def get_indicator_unit(indicator: str) -> str:
    """
    Retourne l'unité de mesure pour un indicateur donné.
    
    Args:
        indicator: Nom de l'indicateur
    
    Returns:
        Unité de mesure
    """
    units = {
        "gdp_monthly_growth": "%",
        "inflation_rate": "%",
        "unemployment_rate": "%",
        "consumer_price_index": "",
        "interest_rate": "%",
        "currency_exchange_usd": "contre $",
        "imports_value": "M$",
        "exports_value": "M$",
        "gov_spending": "M",
        "debt_gdp_ratio": "%",
        "budget_deficit_percent": "%",
        "population_total": "hab",
        "population_growth_rate": "%",
        "migration_balance": "pers",
        "crime_rate": "pour 100k",
        "homeless_rate": "%",
        "suicide_rate": "pour 100k",
        "internet_penetration": "%",
        "hospital_occupancy_rate": "%",
        "covid_cases": "cas",
        "covid_deaths": "décès",
        "vaccination_rate": "%",
        "health_expenditure_gdp": "%",
        "life_expectancy": "ans",
        "infant_mortality_rate": "pour 1k",
        "hospital_beds_per_1000": "lits",
        "co2_emissions": "t/hab",
        "air_quality_index": "AQI",
        "energy_consumption": "TWh",
        "renewable_energy_rate": "%",
        "forest_area_percent": "%",
        "employment_rate": "%",
        "youth_unemployment_rate": "%",
        "average_wage": "",
        "part_time_rate": "%",
        "working_hours_average": "h",
        "military_expenditure_gdp": "%",
        "police_force_size": "pour 100k",
        "public_transport_usage": "%",
        "road_quality_index": "/10",
        "infrastructure_investment": "M",
        "literacy_rate": "%",
        "education_spending_gdp": "%",
        "school_dropout_rate": "%",
        "corruption_index": "/100",
        "trust_in_government_percent": "%"
    }
    return units.get(indicator, "")


def main():
    """
    Fonction principale de l'interface Streamlit.
    """
    st.set_page_config(
        page_title="Simulateur d'Évolution d'un Pays (2020-2024)",
        page_icon="🌍",
        layout="wide"
    )
    
    st.title("🌍 Simulateur d'Évolution d'un Pays (2020-2024)")
    
    if 'game_started' not in st.session_state:
        st.session_state.game_started = False
    if 'game_engine' not in st.session_state:
        st.session_state.game_engine = None
    if 'current_event' not in st.session_state:
        st.session_state.current_event = None
    if 'game_state' not in st.session_state:
        st.session_state.game_state = {}
    
    if st.sidebar.checkbox("Mode débogage"):
        st.header("Aperçu des données chargées")
        try:
            file_path = os.path.join('data', '2020_pays_data_v3.xlsx')
            if os.path.exists(file_path):
                df = pd.read_excel(file_path, index_col=0)
                df_clean = df.copy()
                for col in df_clean.columns:
                    df_clean[col] = df_clean[col].astype(str)
                st.write(f"Nombre d'indicateurs: {len(df)}")
                st.write(f"Pays disponibles: {df.columns.tolist()}")
                st.subheader("Aperçu des données:")
                st.write(df_clean)
                selected_country_debug = st.selectbox("Sélectionner un pays à inspecter:", df.columns.tolist())
                country_data = df[selected_country_debug]
                country_df = pd.DataFrame({'Indicator': country_data.index, 'Value': country_data.values})
                country_df['Value'] = country_df['Value'].astype(str)
                st.subheader(f"Données pour {selected_country_debug}:")
                st.write(country_df)
                st.subheader(f"Données détaillées pour {selected_country_debug}:")
                for idx, value in country_data.items():
                    st.text(f"{idx}: {value}")
            else:
                st.error(f"Fichier non trouvé: {file_path}")
        except Exception as e:
            st.error(f"Erreur lors du chargement des données: {e}")
            st.exception(e)
    
    if not st.session_state.game_started:
        st.header("Bienvenue dans le simulateur d'évolution d'un pays")
        st.write("""
        Dans ce jeu, vous allez incarner la gouvernance d'un pays réel de 2020 à 2024.
        Chaque mois, des événements se produiront et vous devrez prendre des décisions
        qui affecteront les indicateurs socio-économiques de votre pays.
        """)
        countries = load_available_countries()
        selected_country = st.selectbox("Choisissez un pays :", countries)
        if st.button("Commencer la simulation"):
            with st.spinner("Initialisation de la simulation..."):
                st.session_state.game_engine = GameEngine(selected_country.lower())
                st.session_state.game_state = st.session_state.game_engine.initialize_game()
                st.session_state.game_started = True
            st.rerun()
    
    else:
        game_engine = st.session_state.game_engine
        game_state = st.session_state.game_state
        
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            st.markdown(f"**Pays:** {game_engine.country_model.country_name.capitalize()}")
        with col2:
            st.markdown(f"**Date:** {game_state['current_date'].strftime('%B %Y')}")
        with col3:
            st.markdown(f"**Tour:** {game_state['turn']}/{game_state['max_turns']}")
        with col4:
            if st.button("Auto Simulation"):
                with st.spinner("Simulation automatique en cours..."):
                    final_state = game_engine.auto_simulate_to_end()
                    st.session_state.game_state = final_state
                    st.session_state.current_event = None
                st.success("Simulation automatique terminée!")
                st.rerun()
        with col5:
            if st.button("Réinitialiser la simulation"):
                st.session_state.game_started = False
                st.session_state.game_engine = None
                st.session_state.current_event = None
                st.session_state.game_state = {}
                st.rerun()
        
        col_event, col_state = st.columns([6, 4])
        
        impact_colors = st.session_state.get('impact_colors', {})
        
        with col_state:
            st.subheader("État actuel du pays")
            categories = game_engine.get_country_indicators_by_category()
            for category, indicators in categories.items():
                prefix = "🟢 " if impact_colors.get(category) == "positive" else ("🔴 " if impact_colors.get(category) == "negative" else "")
                with st.expander(prefix + category):
                    for indicator in indicators:
                        if indicator in game_state["country_state"]:
                            value = game_state["country_state"][indicator]
                            unit = get_indicator_unit(indicator)
                            if isinstance(value, float):
                                if indicator.endswith("_rate") or indicator.endswith("_percent"):
                                    formatted_value = f"{value:.2f}{unit}"
                                elif indicator in ["population_total"]:
                                    formatted_value = f"{int(value):,}{unit}"
                                else:
                                    formatted_value = f"{value:.2f}{unit}"
                            else:
                                formatted_value = f"{value}{unit}"
                            st.metric(label=format_indicator_name(indicator), value=formatted_value)
        
        with col_event:
            if game_state.get("game_over", False):
                st.header("Fin de la simulation")
                st.write("""
                La simulation est terminée. Vous pouvez maintenant comparer l'évolution
                simulée de votre pays avec son évolution réelle.
                """)
                
                st.subheader("Historique des décisions")
                decisions = game_engine.get_decisions_history()
                
                for i, decision in enumerate(decisions):
                    with st.expander(f"{decision['date']} - {decision['event_title']}"):
                        st.write(f"**Description:** {decision['event_description']}")
                        st.write(f"**Votre choix:** {decision['choice_text']}")
                        st.write("**Effets:**")
                        for indicator, effect in decision['effects'].items():
                            st.write(f"- {format_indicator_name(indicator)}: {effect:+.2f}{get_indicator_unit(indicator)}")
                
                if 'show_reality_comparison' not in st.session_state:
                    st.session_state['show_reality_comparison'] = False

                if st.button("Comparer avec la réalité"):
                    st.session_state['show_reality_comparison'] = True

                if st.session_state['show_reality_comparison']:
                    st.info("Choisissez une catégorie à comparer.")
                    cat_options = ["ÉCONOMIE", "SOCIAL", "SANTÉ", "EMPLOI/TRAVAIL"]
                    chosen_cat = st.selectbox("Catégorie :", cat_options)

                    if st.button("Afficher les graphiques"):
                        try:
                            real_data = load_reality_data_2024(game_engine.country_model.country_name)
                            sim_final_state = game_state["country_state"]
                            comparator_categories = get_analysis_categories()
                            relevant_indicators = comparator_categories[chosen_cat]
                            sim_cat = {k: v for k, v in sim_final_state.items() if k in relevant_indicators}
                            real_cat = {k: v for k, v in real_data.items() if k in relevant_indicators}
                            from analysis.visualizer import plot_indicator_comparison
                            for ind in relevant_indicators:
                                sim_val = sim_cat.get(ind)
                                real_val = real_cat.get(ind)
                                if sim_val is None or real_val is None:
                                    print(f"[DEBUG] Indicateur manquant dans simulation ou réalité : {ind}")
                                    continue
                                plot_indicator_comparison(ind, sim_val, real_val)
                        except Exception as e:
                            st.error(f"Erreur : {e}")

                    if st.button("Fermer la comparaison"):
                        st.session_state['show_reality_comparison'] = False

            else:
                if st.session_state.current_event is None:
                    st.subheader("Tirage d'un événement")
                    if st.button("Tirer un événement"):
                        st.session_state.current_event = game_engine.draw_event()
                        st.rerun()
                else:
                    event = st.session_state.current_event
                    st.subheader(event["title"])
                    st.write(event["description"])
                    st.write("**Choisissez une option:**")
                    for choice in event["choices"]:
                        if st.button(choice["text"], key=f"choice_{choice['id']}"):
                            st.session_state.game_state = game_engine.process_choice(choice["id"])
                            st.session_state.current_event = None
                            effects = {**st.session_state.game_state.get("applied_effects", {}), **st.session_state.game_state.get("auto_changes", {})}
                            impact = {}
                            cat_map = game_engine.get_country_indicators_by_category()
                            for cat, inds in cat_map.items():
                                delta = sum(effects.get(ind, 0) for ind in inds)
                                if delta > 0:
                                    impact[cat] = "positive"
                                elif delta < 0:
                                    impact[cat] = "negative"
                            st.session_state['impact_colors'] = impact
                            if "applied_effects" in st.session_state.game_state:
                                st.success("Décision appliquée!")
                                with st.expander("Voir les effets de votre décision"):
                                    st.write("**Effets directs:**")
                                    for indicator, effect in st.session_state.game_state["applied_effects"].items():
                                        st.write(f"- {format_indicator_name(indicator)}: {effect:+.2f}{get_indicator_unit(indicator)}")
                                    st.write("**Effets secondaires:**")
                                    for indicator, effect in st.session_state.game_state["auto_changes"].items():
                                        st.write(f"- {format_indicator_name(indicator)}: {effect:+.2f}{get_indicator_unit(indicator)}")
                            if st.session_state.game_state.get("game_over", False):
                                st.warning("La simulation est terminée!")
                            st.rerun()


if __name__ == "__main__":
    main()
