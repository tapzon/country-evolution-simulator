**Documentation Projet Python : Simulateur d'Évolution d’un Pays (2020–2024)**

## **Objectif du projet**

L’idée centrale de ce travail était de bâtir une simulation interactive où l’utilisateur prend les commandes de la politique intérieure d’un pays réel. À chaque tour de jeu (2 mois dans la chronologie de 2020 à 2024\)  des événements aléatoires surviennent ; le joueur choisit alors une réponse politique et observe les réactions en chaîne sur les indicateurs macro- et socio-économiques. Une fois le calendrier virtuel arrivé à son terme, on confronte la trajectoire fictive engendrée par ces décisions à l’évolution réellement observée du pays pendant la même période.

## **Données utilisées**

Pour chaque pays sélectionnable, deux jeux de données ont servi de référence : le premier capture l’état des pays au 1ᵉʳ janvier 2020 à travers plusieurs indicateurs comme le PIB, inflation, chômage, dépenses publiques, taux de pauvreté, etc. Le 2nd fichier dispose de ces mêmes indicateurs mais sur la période de 2024\.

## **Durée de la simulation**

La partie commence en janvier 2020 et s’achève en décembre 2024, ce qui représente 30 tours de jeu puisque chaque tour couvre deux mois. Le but est de donner suffisamment de temps sans alourdir excessivement la durée d’une session.

## **Déroulement du jeu**

1\. Initialisation

Au lancement, l’utilisateur sélectionne un pays : France, Brésil, Inde ou tout autre disponible dans le dossier data. Le programme charge alors le fichier Excel correspondant à 2020 et instancie un objet **CountryModel** qui contient l’ensemble de ses variables de départ.

2\. Déroulement

À chaque nouveau mois, le moteur **GameEngine** orchestre 3 étapes successives.  
Tout d’abord, le **EventManager** tire aléatoirement un événement classé dans l’une des catégories qu’on a mis à disposition : économie, santé, social, environnement, marché du travail, sécurité ou éducation. Le module fournit un titre, une courte description contexte et trois options de réponse que le joueur doit départager.  
Ensuite, l’option choisie déclenche deux couches d’effets : d’un côté l’impact direct prévu par le concepteur du scénario, de l’autre les retombées indirectes calculées par **StatsUpdater**. Ainsi, décider d’augmenter massivement les dépenses budgétaires peut relancer la croissance mais (via l’inflation) accentuer la tension sur l’emploi.  
Enfin, l’état du pays mis à jour est archivé dans une table mensuelle. Cette persistance permettra de tracer l’évolution complète de la partie une fois la simulation terminée.

3\. Fin du jeu

Au terme de décembre 2024, le module **Comparator** importe les données réelles 2020-2024 du pays concerné. Il juxtapose alors les données issues du jeu et celles des véritables données de 2024\. Selon la catégorie sélectionnée dans la liste déroulante, le **Visualizer** produit des graphiques de synthèse pour aider l’utilisateur à évaluer la pertinence et l’originalité de ses choix politiques.

**Implémentation Python et Structure des modules**

project/  
│  
├── data/                   \# Fichiers .xlsx des pays  
├── simulation/  
│   ├── game\_engine.py      \# Boucle principale sur 30 tours  
│   ├── event\_manager.py    \# Tirage et application des événements  
│   ├── country\_model.py    \# Représentation de l’état du pays  
│   └── stats\_updater.py    \# Interactions entre variables  
├── analysis/  
│   ├── comparator.py       \# Confrontation simulé vs réel  
│   └── visualizer.py       \# Graphiques  
└── main.py                 \# Point d’entrée du programme

## **Extensions** 

Pour rendre l’expérience plus intuitive, une interface Streamlit a été mise en place. L’utilisateur profite ainsi d’un tableau de bord (local) : boutons de choix pour les événements, graphiques et un onglet « Debug » permettant d’inspecter la base 2020 avant de commencer. Un second bouton « Simulation automatique » permet d'atteindre directement la fin du jeu, c'est-à-dire que le programme pioche des réponses au hasard (entre les 3 choix proposés) et déroule la partie jusqu’à la comparaison finale. C’est en effet pratique pour tester rapidement l’algorithme et voir les résultats à travers les graphiques.

## **Explication et Fonctionnement des fichiers**

Dans la section suivante, nous passons en revue fichier par fichier, le rôle et le fonctionnement de chaque composant du projet.

#### **1\) main.py**

**Fonctions :** Dans main.py, tout tourne autour de quatre fonctions. load\_available\_countries() lit simplement le classeur Excel de référence et renvoie la liste des pays que l’on pourra sélectionner. format\_indicator\_name() remet les intitulés d’indicateurs en bon français (accents, capitales, espaces), tandis que get\_indicator\_unit() associe à chacun son unité. Enfin, main() monte l’interface Streamlit : elle initialise la session, expose les boutons de décision et déclenche l’exécution du moteur de jeu à chaque interaction.

**Interactions :** Ce script fait le lien entre l’utilisateur et la mécanique interne. Au démarrage, il instancie le GameEngine, puis, à chaque tour, il relaie les nouvelles valeurs aux modules d’analyse pour comparer la partie en cours à la trajectoire historique. Les états sont stockés dans session\_state afin de conserver la progression entre deux rafraîchissements de page. Deux raccourcis existent, un mode “simulation automatique” qui laisse l’IA choisir au hasard et un mode “debug “ qui affiche directement les données de 2020\.

**2\) simulation/country\_model.py**

**Fonctions :** Le fichier country\_model.py encapsule l’état du pays dans une classe unique. Dès l’instanciation, \_load\_initial\_data() lit l’Excel, traduit les en-têtes via un mapping et stocke le tout. Si un pays manque à l’appel, \_get\_default\_values() renvoie un set d’indicateurs plausibles pour éviter une erreur. En cours de partie, update\_indicators() applique les choix du joueur, alors que \_validate\_indicator() garde chaque variable dans une limite réaliste. La méthode advance\_time() fait progresser la simulation de deux mois et get\_indicators\_by\_category() regroupe les stats par thème pour l’affichage.

**Interactions :** Ce modèle est surtout utilisé par le fichier contenant notre GameEngine. C'est-à-dire qu'il lui passe un objet dont les valeurs évoluent puis récupère les ajustements calculés par StatsUpdater. À chaque tour, save\_current\_state() archive un snapshot dans l’historique, que l’on ressortira plus tard pour la comparaison “simulé vs réel”.

**3\) simulation/event\_manager.py**

**Fonctions :** Dans event\_manager.py, la méthode \_define\_events() recense tous les événements : pour chacun, on stocke l’identifiant, la catégorie, le titre, la description et les trois options de réponse avec leurs effets chiffrés. La partie commence toujours par une série COVID-19 conservée dans \_startup\_queue, afin de refléter le contexte réel de 2020\. À chaque tour, draw\_random\_event() fournit l’événement suivant : il épuise d’abord la file de démarrage, puis pioche aléatoirement dans le reste tout en évitant les doublons. Enfin, apply\_choice\_effects() traduit la décision du joueur en deltas d’indicateurs que le moteur appliquera au pays.

**Interactions :** Le GameEngine appelle l’EventManager pour obtenir un événement, afficher ses choix et récupérer les effets associés. Ces effets sont ensuite passés au CountryModel, qui met à jour les variables économiques et sociales. 

**4\) simulation/game\_engine.py**

**Fonctions :** initialize\_game() commence par charger le pays choisi puis lance la boucle de simulation. À chaque tour, draw\_event() interroge l’EventManager pour récupérer un nouvel événement à soumettre au joueur. Une fois la décision prise, process\_choice() applique d’abord les effets directs aux indicateurs, transmet ces valeurs au StatsUpdater pour calculer les répercussions secondaires, puis avance le calendrier de deux mois. Pour les démonstrations rapides, auto\_simulate\_to\_end() joue la partie en sélectionnant des réponses aléatoires jusqu’en décembre 2024\. Enfin, get\_decisions\_history() conserve la chronologie complète des choix, utile pour l’analyse ou l’export.

**Interactions :** Le GameEngine manipule le CountryModel pour mettre à jour l’état du pays, convoque l’EventManager afin d’alimenter le récit en événements et délègue au StatsUpdater les calculs d’effets indirects. Il renvoie ensuite à main.py, les informations nécessaires à l’affichage. Ainsi on a le cycle suivant :   
présentation → décision → mise à jour → avance du temps.

**5\) simulation/stats\_updater.py**

**Fonctions :** Le fichier stats\_updater.py formalise le système d’interactions entre indicateurs. influence\_coefficients est un dictionnaire qui décrit, pour chaque variable, son influence sur les autres (par exemple, une hausse du chômage retranche automatiquement une fraction du PIB). La méthode update\_country\_stats() calcule les variations attendues en fonction de l’état du pays puis ramène chaque résultat dans des bornes crédibles afin d’éviter les écarts irréalistes. Lorsque la relation n’est pas linéaire comme une saturation hospitalière qui accroît brutalement la mortalité alors la méthode \_apply\_specific\_rules() applique des formules qui lui sont propres.

**Interactions :** À la fin de chaque tour, le GameEngine interroge le StatsUpdater. Celui-ci récupère l’état instantané fourni par le CountryModel, génère les ajustements automatiques dictés par les relations économiques et sociales puis renvoie ces corrections que le moteur applique immédiatement. Grâce à cette étape, chaque décision du joueur déclenche un ensemble cohérent de réactions secondaires.

**6\) analysis/comparator.py**

**Fonctions :** Dans comparator.py, clean\_numeric() normalise les colonnes Excel. Elle remplace les virgules utilisées comme séparateurs de milliers, corrige les cellules mal typées et convertit l’ensemble des valeurs au format numérique. Le dictionnaire indicator\_mapping fait correspondre chaque libellé Excel au nom standard retenu dans le projet. Sur cette base, load\_reality\_data\_2024() localise le classeur du pays sélectionné, effectue les conversions nécessaires et renvoie un DataFrame propre. Enfin, get\_indicators\_by\_category() répartit les indicateurs par thème afin de simplifier les comparaisons qu’on compte faire.

**Interactions :** Le module intervient à la fin du jeu. Plus précisément, main.py l’appelle pour récupérer l’évolution réelle 2020-2024, puis transmet ces données au Visualizer (voir 7)), qui trace les graphiques “simulation vs réalité”.

**7\) analysis/visualizer.py**

**Fonctions :** plot\_indicator\_comparison() génère un graphique à barres comparant pour chaque indicateur la valeur simulée à la valeur réelle observée en 2024\. Le tracé est réalisé avec matplotlib puis directement intégré à l’interface Streamlit.

**Interactions :** Il exploite les données nettoyées par comparator.py pour produire des visuels “simulation vs réalité”, immédiatement affichés dans le tableau de bord Streamlit afin que l’utilisateur évalue d’un coup d’œil l’écart entre ses décisions et l’évolution historique du pays.

**8\) Autres**

Concernant les fichiers \_\_init\_\_.py vides présents dans les dossiers analysis et simulation, ils servent à marquer ces répertoires comme des packages Python. Sans ces fichiers, Python ne reconnaîtrait pas ces dossiers comme des packages importables, ce qui empêcherait des instructions comme from simulation.game\_engine import GameEngine ou from analysis.comparator import load\_reality\_data\_2024 de fonctionner correctement.

**Bibliothèques utilisés :** pandas, matplotlib, streamlit

**Sources des données :** 

[https://www.imf.org/external/datamapper/NGDP\_RPCH@WEO/CHN/IND/JPN/USA/EU?year=2024](https://www.imf.org/external/datamapper/NGDP_RPCH@WEO/CHN/IND/JPN/USA/EU?year=2024)  
[https://www.imf.org/external/datamapper/NGDPDPC@WEO](https://www.imf.org/external/datamapper/NGDPDPC@WEO)  
[https://comtradeplus.un.org/](https://comtradeplus.un.org/)  
[https://data.worldbank.org/indicator/SP.POP.GROW](https://data.worldbank.org/indicator/SP.POP.GROW)  
[https://data.worldbank.org/indicator/SP.POP.GROW](https://data.worldbank.org/indicator/SP.POP.GROW)  
[https://ourworldindata.org/covid-cases](https://ourworldindata.org/covid-cases)  
[https://ilostat.ilo.org/](https://ilostat.ilo.org/)  
[https://data.oecd.org/employment.htm](https://data.oecd.org/employment.htm)  
https://www.sipri.org/databases/milex