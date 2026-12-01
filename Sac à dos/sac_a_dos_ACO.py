import random
import numpy as np

# ACO pour le problème du sac à dos (0/1 knapsack)
# Même structure que l'ACO du TSP :
#   - une fourmi construit une solution objet par objet,
#   - le choix de l'objet suivant dépend des phéromones et d'une heuristique,
#   - les phéromones s'évaporent puis les bonnes solutions en déposent.

# Données de l'exemple : sac de 15 kg
# objets : ($4, 12kg), ($2, 2kg), ($2, 1kg), ($1, 1kg), ($10, 4kg)
valeurs = [4, 2, 2, 1, 10]
poids = [12, 2, 1, 1, 4]
capacite = 15
nb_objets = len(valeurs)

# Niveaux de phéromones sur chaque objet
pheromone_objets = np.ones(nb_objets)

# Paramètres de l'algorithme ACO
num_ants = 20
taux_evaporation = 0.5
depot_pheromones = 1.0
alpha = 1.0
beta = 2.0
pheromone_min = 0.01  # évite qu'un objet ne soit jamais choisi


# Fonction pour calculer la valeur totale d'une solution
def calculer_valeur_totale(solution):
    return sum(valeurs[j] for j in solution)


# Fonction pour calculer le poids total d'une solution
def calculer_poids_total(solution):
    return sum(poids[j] for j in solution)


# Fonction pour effectuer le tour d'une fourmi : elle remplit le sac
def tour_de_fourmi():
    solution = []
    poids_actuel = 0

    while True:
        probabilites = calculer_probabilites(solution, poids_actuel)
        if not probabilites:  # plus aucun objet ne rentre dans le sac
            break
        prochain_objet = choisir_prochain_objet(probabilites)
        solution.append(prochain_objet)
        poids_actuel += poids[prochain_objet]

    return solution


# Fonction pour calculer les probabilités de choix des objets encore possibles
def calculer_probabilites(solution, poids_actuel):
    probabilites = []

    for objet in range(nb_objets):
        # l'objet ne doit pas être déjà pris et doit rentrer dans le sac
        if objet not in solution and poids_actuel + poids[objet] <= capacite:
            heuristique = valeurs[objet] / poids[objet]  # rapport valeur/poids
            pheromone = pheromone_objets[objet]
            probabilite = (pheromone ** alpha) * (heuristique ** beta)
            probabilites.append((objet, probabilite))

    total_prob = sum(prob for _, prob in probabilites)
    probabilites = [(objet, prob / total_prob) for objet, prob in probabilites]

    return probabilites


# Fonction pour choisir le prochain objet en fonction des probabilités
def choisir_prochain_objet(probabilites):
    rand = random.random()
    prob_cumulative = 0

    for objet, prob in probabilites:
        prob_cumulative += prob
        if rand <= prob_cumulative:
            return objet
    return probabilites[-1][0]  # sécurité contre les erreurs d'arrondi


# Fonction pour mettre à jour les niveaux de phéromones sur les objets
def mettre_a_jour_pheromones(solutions):
    global pheromone_objets

    # Évaporation
    pheromone_objets = pheromone_objets * (1 - taux_evaporation)

    # Dépôt : plus la solution a de valeur, plus elle dépose de phéromones
    valeur_max = sum(valeurs)
    for solution in solutions:
        valeur = calculer_valeur_totale(solution)
        for objet in solution:
            pheromone_objets[objet] += depot_pheromones * valeur / valeur_max

    pheromone_objets = np.maximum(pheromone_objets, pheromone_min)


# Fonction principale de l'ACO pour trouver la meilleure solution
def colonie_de_fourmis(nb_fourmis, nb_iterations):
    meilleure_solution = None
    meilleure_valeur = -1

    for iteration in range(nb_iterations):
        solutions_fourmis = [tour_de_fourmi() for _ in range(nb_fourmis)]
        mettre_a_jour_pheromones(solutions_fourmis)

        meilleure_solution_actuelle = max(solutions_fourmis, key=calculer_valeur_totale)
        meilleure_valeur_actuelle = calculer_valeur_totale(meilleure_solution_actuelle)

        if meilleure_valeur_actuelle > meilleure_valeur:
            meilleure_solution = meilleure_solution_actuelle
            meilleure_valeur = meilleure_valeur_actuelle

    return meilleure_solution


# Paramètres de l'ACO
nb_iterations_aco = 100

# Appliquer l'Algorithme de Colonie de Fourmis (ACO)
solution_finale = colonie_de_fourmis(num_ants, nb_iterations_aco)

# Afficher les résultats
print("Meilleure Solution (indices des objets):", sorted(solution_finale))
print("Valeur Totale:", calculer_valeur_totale(solution_finale))
print("Poids Total:", calculer_poids_total(solution_finale), "/", capacite)