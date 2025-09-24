"""
Module principal gérant la boucle de jeu et coordonnant les différents composants.
"""
from datetime import datetime
import random
from typing import Dict, List, Any, Optional, Tuple

from simulation.country_model import CountryModel
from simulation.event_manager import EventManager
from simulation.stats_updater import StatsUpdater


class GameEngine:
    
    def __init__(self, country_name: str):
        # Initialise le moteur de jeu avec le pays choisi.
        
        self.country_model = CountryModel(country_name)
        self.event_manager = EventManager(country_name)
        self.stats_updater = StatsUpdater()
        
        self.current_event = None
        self.game_over = False
        self.turn_count = 1
        self.max_turns = 30  # 30 tours (1 tour = 2 mois) de janvier 2020 à décembre 2024
        
        self.decisions_history = []
    
    def initialize_game(self) -> Dict[str, Any]:
        # Initialise le jeu et retourne l'état initial du pays.
        
        return {
            "country_state": self.country_model.get_current_state(),
            "current_date": self.country_model.current_date,
            "turn": self.turn_count,
            "max_turns": self.max_turns,
            "game_over": self.game_over
        }
    
    def draw_event(self) -> Dict[str, Any]:
        # Mettre à jour la date courante dans le gestionnaire d'événements
        self.event_manager.set_current_date(self.country_model.current_date)
        self.current_event = self.event_manager.draw_random_event()
        
        return self.current_event
    
    def process_choice(self, choice_id: int) -> Dict[str, Any]:
        # Traite le choix du joueur et met à jour l'état du pays.
        if self.game_over:
            return {"game_over": True, "message": "Le jeu est terminé."}
        
        if not self.current_event:
            return {"error": "Aucun événement en cours. Tirez d'abord un événement."}
        
        # Récupérer l'état actuel du pays
        country_state = self.country_model.get_current_state()
        
        # Appliquer les effets du choix sur l'état du pays
        choice_effects = self.event_manager.apply_choice_effects(
            country_state, self.current_event, choice_id
        )
        self.country_model.update_indicators(choice_effects)
        
        # Mettre à jour l'état du pays en fonction des interactions entre variables
        auto_changes = self.stats_updater.update_country_stats(self.country_model.get_current_state())
        self.country_model.update_indicators(auto_changes)
        
        # Enregistrer la décision dans l'historique
        choice_text = "Choix inconnu"
        for choice in self.current_event["choices"]:
            if choice["id"] == choice_id:
                choice_text = choice["text"]
                break
        
        self.decisions_history.append({
            "date": self.country_model.current_date.strftime('%Y-%m-%d'),
            "event_title": self.current_event["title"],
            "event_description": self.current_event["description"],
            "choice_id": choice_id,
            "choice_text": choice_text,
            "effects": choice_effects
        })
        
        # Sauvegarder l'état actuel du pays
        self.country_model.save_current_state()
        
        # Avancer dans le temps
        continue_game = self.country_model.advance_time()
        
        if not continue_game:
            self.game_over = True
        else:
            self.turn_count += 1
        
        # Préparer les informations à retourner
        result = {
            "country_state": self.country_model.get_current_state(),
            "current_date": self.country_model.current_date,
            "turn": self.turn_count,
            "max_turns": self.max_turns,
            "applied_effects": choice_effects,
            "auto_changes": auto_changes,
            "game_over": self.game_over
        }
        
        return result
    
    def auto_simulate_to_end(self) -> Dict[str, Any]:
        # Simule automatiquement jusqu'à la fin du jeu en faisant des choix aléatoires.
        while not self.game_over:
            # Tirer un événement aléatoire
            self.current_event = self.draw_event()
            
            # Sélectionner un choix aléatoire parmi les options disponibles
            choice_id = random.choice([choice["id"] for choice in self.current_event["choices"]])
            
            # Appliquer ce choix
            result = self.process_choice(choice_id)
            
            # Mettre à jour l'état du jeu
            if result.get("game_over", False):
                self.game_over = True
        
        # Retourner l'état final du pays après simulation
        return {
            "country_state": self.country_model.get_current_state(),
            "current_date": self.country_model.current_date,
            "turn": self.turn_count,
            "max_turns": self.max_turns,
            "game_over": self.game_over,
            "decisions_history": self.decisions_history
        }
    
    def get_decisions_history(self) -> List[Dict[str, Any]]:
        # Retourne l'historique des décisions prises.
        return self.decisions_history
    
    def get_country_history(self) -> Dict[str, Dict[str, Any]]:
        """
        Retourne l'historique complet de l'état du pays.
        
        Returns:
            Dictionnaire des états mensuels indexé par date
        """
        return self.country_model.get_all_states()
    
    def get_country_indicators_by_category(self) -> Dict[str, List[str]]:
        """
        Retourne les indicateurs du pays regroupés par catégorie.
        
        Returns:
            Dictionnaire des catégories avec leurs indicateurs
        """
        return self.country_model.get_indicators_by_category()