import numpy as np

# ---------------------------------------------------------------------------
# Principe : PSO continu + encodage par "clés aléatoires" (random keys)
# - Chaque particule est un vecteur de n réels (n = nombre de villes).
# - Pour évaluer une particule, on la décode en tournée (permutation) avec
#   np.argsort : l'ordre des valeurs donne l'ordre de visite des villes.
# - Les équations de mise à jour (vitesse / position) restent celles du PSO
#   classique, comme dans le code de départ.
# ---------------------------------------------------------------------------


def decode_tour(x):
    # Transforme le vecteur continu x en une permutation de villes
    return np.argsort(x)


def objective_function(x, dist_matrix):
    # Longueur totale de la tournée (retour à la ville de départ inclus)
    tour = decode_tour(x)
    next_tour = np.roll(tour, -1)
    return np.sum(dist_matrix[tour, next_tour])


def build_distance_matrix(cities):
    # Matrice des distances euclidiennes entre toutes les villes
    diff = cities[:, np.newaxis, :] - cities[np.newaxis, :, :]
    return np.sqrt(np.sum(diff ** 2, axis=2))


def pso_tsp(dist_matrix, num_particles, num_iterations, inertia_weight_min, inertia_weight_max,
            cognitive_coeff, social_coeff, position_min, position_max, velocity_min, velocity_max):
    n = dist_matrix.shape[0]

    # Initialiser les positions et les vitesses des particules de manière aléatoire
    particles_position = np.random.uniform(position_min, position_max, size=(num_particles, n))
    particles_velocity = np.random.uniform(velocity_min, velocity_max, size=(num_particles, n))

    # Initialiser les meilleurs personnels
    personal_best_positions = particles_position.copy()
    personal_best_values = np.array([objective_function(p, dist_matrix) for p in particles_position])

    # Initialiser le meilleur global
    global_best_index = np.argmin(personal_best_values)
    global_best_position = personal_best_positions[global_best_index, :].copy()
    global_best_value = personal_best_values[global_best_index]

    history = [global_best_value]

    for iteration in range(num_iterations):
        # Poids d'inertie qui décroît de max vers min (exploration puis exploitation)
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

            # Mise à jour du meilleur personnel (valeur ET position)
            current_value = objective_function(particles_position[i, :], dist_matrix)
            if current_value < personal_best_values[i]:
                personal_best_values[i] = current_value
                personal_best_positions[i, :] = particles_position[i, :]

        # Mise à jour du meilleur global
        global_best_index = np.argmin(personal_best_values)
        if personal_best_values[global_best_index] < global_best_value:
            global_best_value = personal_best_values[global_best_index]
            global_best_position = personal_best_positions[global_best_index, :].copy()

        history.append(global_best_value)

    best_tour = decode_tour(global_best_position)
    return best_tour, global_best_value, history


if __name__ == "__main__":
    np.random.seed(42)

    # Générer des villes aléatoires
    n_cities = 20
    cities = np.random.uniform(0, 100, size=(n_cities, 2))
    dist_matrix = build_distance_matrix(cities)

    # Paramètres du PSO
    num_particles = 100
    num_iterations = 500
    inertia_weight_min = 0.4
    inertia_weight_max = 0.9
    cognitive_coeff = 2.0
    social_coeff = 2.0
    position_min, position_max = 0.0, 1.0
    velocity_min, velocity_max = -0.2, 0.2

    best_tour, best_value, history = pso_tsp(dist_matrix, num_particles, num_iterations,
                                             inertia_weight_min, inertia_weight_max,
                                             cognitive_coeff, social_coeff,
                                             position_min, position_max,
                                             velocity_min, velocity_max)

    print("Meilleure tournée trouvée :", best_tour.tolist() + [int(best_tour[0])])
    print("Longueur de la tournée    :", round(best_value, 2))