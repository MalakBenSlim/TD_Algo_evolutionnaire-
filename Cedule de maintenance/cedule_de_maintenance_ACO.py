import random
import itertools
import numpy as np

# ---------------------------------------------------------------------------
# ACO pour la cédule de maintenance (maximiser la plus petite réserve de puissance)
#   - une fourmi construit une cédule complète, unité par unité,
#   - pour chaque unité, elle choisit un bloc de maintenance (ex: 0110)
#     selon les phéromones et une heuristique,
#   - les phéromones s'évaporent puis les bonnes cédules en déposent.
# Les phéromones sont portées par les couples (unité, bloc de maintenance).
# ---------------------------------------------------------------------------

# Données du problème
capacites = [20, 15, 35, 40, 15, 15, 10]   # MW par unité
demande = [80, 90, 65, 70]                  # MW par intervalle
capacite_totale = sum(capacites)            # 150 MW
nb_unites = len(capacites)
nb_intervalles = len(demande)

# Maintenances possibles par unité (1 = en maintenance pendant l'intervalle)
blocs_2 = [(1, 1, 0, 0), (0, 1, 1, 0), (0, 0, 1, 1)]                   # unités 1 et 2
blocs_1 = [(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)]     # unités 3 à 7
blocs_possibles = [blocs_2, blocs_2] + [blocs_1] * 5

# Matrice des phéromones : un niveau pour chaque (unité, bloc possible)
pheromone_matrix = [np.ones(len(blocs)) for blocs in blocs_possibles]

# Paramètres de l'algorithme ACO
num_ants = 20
taux_evaporation = 0.5
depot_pheromones = 1.0
alpha = 1.0
beta = 2.0
pheromone_min = 0.01


# Fonction pour calculer les réserves par intervalle d'une cédule
def calculer_reserves(cedule):
    reserves = []
    for t in range(nb_intervalles):
        puissance_perdue = sum(capacites[u] * cedule[u][t] for u in range(nb_unites))
        reserves.append(capacite_totale - puissance_perdue - demande[t])
    return reserves


# Performance d'une cédule = la plus petite réserve (0 si négative, comme dans le cours)
def calculer_performance(cedule):
    return max(0, min(calculer_reserves(cedule)))


# Fonction pour effectuer le tour d'une fourmi : elle construit une cédule
def tour_de_fourmi():
    cedule = [None] * nb_unites
    charge = [0] * nb_intervalles   # puissance déjà en maintenance par intervalle

    # ordre aléatoire des unités pour diversifier les solutions
    ordre_unites = list(range(nb_unites))
    random.shuffle(ordre_unites)

    for unite in ordre_unites:
        probabilites = calculer_probabilites(unite, charge)
        indice_bloc = choisir_prochain_bloc(probabilites)
        bloc = blocs_possibles[unite][indice_bloc]
        cedule[unite] = bloc
        for t in range(nb_intervalles):
            charge[t] += capacites[unite] * bloc[t]

    return cedule


# Fonction pour calculer les probabilités de choix d'un bloc pour une unité
def calculer_probabilites(unite, charge):
    probabilites = []

    for indice, bloc in enumerate(blocs_possibles[unite]):
        # heuristique : plus petite réserve obtenue si on choisit ce bloc (avec la charge déjà placée)
        reserve_min = min(capacite_totale - (charge[t] + capacites[unite] * bloc[t]) - demande[t]
                          for t in range(nb_intervalles))
        heuristique = max(reserve_min, 0.01)
        pheromone = pheromone_matrix[unite][indice]
        probabilite = (pheromone ** alpha) * (heuristique ** beta)
        probabilites.append((indice, probabilite))

    total_prob = sum(prob for _, prob in probabilites)
    probabilites = [(indice, prob / total_prob) for indice, prob in probabilites]

    return probabilites


# Fonction pour choisir le prochain bloc en fonction des probabilités
def choisir_prochain_bloc(probabilites):
    rand = random.random()
    prob_cumulative = 0

    for indice, prob in probabilites:
        prob_cumulative += prob
        if rand <= prob_cumulative:
            return indice
    return probabilites[-1][0]  # sécurité contre les erreurs d'arrondi


# Fonction pour mettre à jour les niveaux de phéromones
def mettre_a_jour_pheromones(cedules):
    # Évaporation
    for unite in range(nb_unites):
        pheromone_matrix[unite] *= (1 - taux_evaporation)

    # Dépôt : plus la plus petite réserve est grande, plus la cédule dépose de phéromones
    for cedule in cedules:
        performance = calculer_performance(cedule)
        for unite in range(nb_unites):
            indice = blocs_possibles[unite].index(cedule[unite])
            pheromone_matrix[unite][indice] += depot_pheromones * performance / capacite_totale

    for unite in range(nb_unites):
        pheromone_matrix[unite] = np.maximum(pheromone_matrix[unite], pheromone_min)


# Fonction principale de l'ACO pour trouver la meilleure cédule
def colonie_de_fourmis(nb_fourmis, nb_iterations):
    meilleure_cedule = None
    meilleure_performance = -1

    for iteration in range(nb_iterations):
        cedules_fourmis = [tour_de_fourmi() for _ in range(nb_fourmis)]
        mettre_a_jour_pheromones(cedules_fourmis)

        meilleure_cedule_actuelle = max(cedules_fourmis, key=calculer_performance)
        meilleure_performance_actuelle = calculer_performance(meilleure_cedule_actuelle)

        if meilleure_performance_actuelle > meilleure_performance:
            meilleure_cedule = meilleure_cedule_actuelle
            meilleure_performance = meilleure_performance_actuelle

    return meilleure_cedule


# Affiche la cédule sous la forme du cours : 0110 0011 0001 ...
def cedule_en_texte(cedule):
    return " ".join("".join(str(b) for b in bloc) for bloc in cedule)


# Paramètres de l'ACO
nb_iterations_aco = 100

# Appliquer l'Algorithme de Colonie de Fourmis (ACO)
cedule_finale = colonie_de_fourmis(num_ants, nb_iterations_aco)

# Afficher les résultats
print("Meilleure Cédule:", cedule_en_texte(cedule_finale))
print("Réserves par intervalle:", calculer_reserves(cedule_finale))
print("Performance (réserve minimale):", calculer_performance(cedule_finale))

# Vérification par recherche exhaustive (9216 combinaisons seulement)
optimum = max(calculer_performance(combo) for combo in itertools.product(*blocs_possibles))
print("Optimum exact (recherche exhaustive):", optimum)