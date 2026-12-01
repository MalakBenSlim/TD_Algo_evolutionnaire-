import itertools
import numpy as np

# ---------------------------------------------------------------------------
# PSO pour la cédule de maintenance (maximiser la plus petite réserve de puissance)
#
# Encodage : chaque unité a une liste de blocs de 4 bits possibles (voir le cours).
#   Une particule est un vecteur de 7 réels dans [0, 1[ (un par unité).
#   Le réel x[u] est décodé en indice de bloc : indice = floor(x[u] * nb_blocs_possibles).
#   => on ne produit que des blocs valides, donc jamais de cédule "illogique".
# ---------------------------------------------------------------------------

# Données du problème
capacities = np.array([20, 15, 35, 40, 15, 15, 10])   # MW par unité
demand = np.array([80, 90, 65, 70])                    # MW par intervalle
total_capacity = capacities.sum()                      # 150 MW

# Maintenances possibles par unité (1 = en maintenance pendant l'intervalle)
blocks_2 = [(1, 1, 0, 0), (0, 1, 1, 0), (0, 0, 1, 1)]            # unités 1 et 2 (2 intervalles)
blocks_1 = [(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)]  # unités 3 à 7 (1 intervalle)
possible_blocks = [np.array(blocks_2), np.array(blocks_2)] + [np.array(blocks_1)] * 5
n = len(capacities)  # nombre d'unités


def decode_schedule(x):
    # Transforme le vecteur continu x en une matrice (unités x intervalles) de 0/1
    rows = []
    for u in range(n):
        k = len(possible_blocks[u])
        index = min(int(x[u] * k), k - 1)
        rows.append(possible_blocks[u][index])
    return np.array(rows)


def compute_reserves(schedule):
    # Réserve par intervalle = capacité totale - puissance en maintenance - demande
    power_in_maintenance = capacities @ schedule   # vecteur de taille 4
    return total_capacity - power_in_maintenance - demand


def objective_function(x):
    # On minimise l'opposé de la plus petite réserve (équivalent à maximiser la plus petite réserve)
    schedule = decode_schedule(x)
    return -np.min(compute_reserves(schedule))


def pso(num_particles, num_iterations, inertia_weight_min, inertia_weight_max, cognitive_coeff, social_coeff,
        position_min, position_max, velocity_min, velocity_max):
    # Initialiser les positions et les vitesses des particules de manière aléatoire
    particles_position = np.random.uniform(position_min, position_max, size=(num_particles, n))
    particles_velocity = np.random.uniform(velocity_min, velocity_max, size=(num_particles, n))

    # Initialiser les meilleurs personnels
    personal_best_positions = particles_position.copy()
    personal_best_values = np.array([objective_function(p) for p in particles_position])

    # Initialiser le meilleur global
    global_best_index = np.argmin(personal_best_values)
    global_best_position = personal_best_positions[global_best_index, :].copy()
    global_best_value = personal_best_values[global_best_index]

    history = [-global_best_value]

    for iteration in range(num_iterations):
        # Poids d'inertie qui décroît de max vers min
        inertia_weight = inertia_weight_max - (inertia_weight_max - inertia_weight_min) * (iteration / num_iterations)

        for i in range(num_particles):
            r1, r2 = np.random.rand(n), np.random.rand(n)

            # Mise à jour de la vitesse
            new_velocity = (inertia_weight * particles_velocity[i, :]
                            + cognitive_coeff * r1 * (personal_best_positions[i, :] - particles_position[i, :])
                            + social_coeff * r2 * (global_best_position - particles_position[i, :]))
            particles_velocity[i, :] = np.clip(new_velocity, velocity_min, velocity_max)

            # Mise à jour de la position
            particles_position[i, :] = np.clip(particles_position[i, :] + particles_velocity[i, :],
                                               position_min, position_max)

            # Mise à jour du meilleur personnel
            current_value = objective_function(particles_position[i, :])
            if current_value < personal_best_values[i]:
                personal_best_values[i] = current_value
                personal_best_positions[i, :] = particles_position[i, :]

        # Mise à jour du meilleur global
        global_best_index = np.argmin(personal_best_values)
        if personal_best_values[global_best_index] < global_best_value:
            global_best_value = personal_best_values[global_best_index]
            global_best_position = personal_best_positions[global_best_index, :].copy()

        history.append(-global_best_value)

    return global_best_position, global_best_value, history


def schedule_to_string(schedule):
    # Affiche la cédule sous la forme du cours : 0110 0011 0001 ...
    return " ".join("".join(str(b) for b in row) for row in schedule)


if __name__ == "__main__":
    np.random.seed(42)

    # Vérification avec le chromosome d'exemple du cours : réserve minimale attendue = 20
    exemple = np.array([[0, 1, 1, 0], [0, 0, 1, 1], [0, 0, 0, 1], [1, 0, 0, 0],
                        [0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]])
    print("Exemple du cours :", schedule_to_string(exemple),
          "-> réserves", compute_reserves(exemple).tolist(),
          "-> performance", max(0, np.min(compute_reserves(exemple))))

    # Paramètres du PSO
    num_particles = 50
    num_iterations = 100
    inertia_weight_min = 0.4
    inertia_weight_max = 0.9
    cognitive_coeff = 2.0
    social_coeff = 2.0
    position_min, position_max = 0.0, 0.999999
    velocity_min, velocity_max = -0.3, 0.3

    best_position, best_value, history = pso(num_particles, num_iterations,
                                             inertia_weight_min, inertia_weight_max,
                                             cognitive_coeff, social_coeff,
                                             position_min, position_max,
                                             velocity_min, velocity_max)

    best_schedule = decode_schedule(best_position)
    reserves = compute_reserves(best_schedule)
    print("\nMeilleure cédule trouvée :", schedule_to_string(best_schedule))
    print("Réserves par intervalle  :", reserves.tolist())
    print("Performance (réserve min) :", max(0, int(np.min(reserves))))

    # Vérification par recherche exhaustive (9216 combinaisons seulement)
    best_exhaustive = max(
        np.min(compute_reserves(np.array(combo)))
        for combo in itertools.product(*[list(b) for b in possible_blocks])
    )
    print("Optimum exact (recherche exhaustive) :", int(best_exhaustive))