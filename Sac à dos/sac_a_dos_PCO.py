import numpy as np

# ---------------------------------------------------------------------------
# PSO binaire pour le problème du sac à dos (0/1 knapsack)
# - Chaque particule est un vecteur binaire de taille n (n = nombre d'objets) :
#   x[j] = 1 si l'objet j est mis dans le sac, 0 sinon.
# - La vitesse reste continue ; elle est transformée en probabilité par une
#   sigmoïde, puis la position est tirée : x[j] = 1 avec la probabilité sigmoid(v[j]).
# - Les solutions qui dépassent la capacité sont réparées (on retire les objets
#   au plus mauvais rapport valeur/poids jusqu'à respecter la capacité).
# ---------------------------------------------------------------------------


def repair(x, values, weights, capacity):
    # Retire les objets au plus faible rapport valeur/poids tant que le sac est trop lourd
    x = x.copy()
    if np.sum(weights * x) > capacity:
        ratio = values / weights
        for j in np.argsort(ratio):  # du pire au meilleur rapport
            if x[j] == 1:
                x[j] = 0
                if np.sum(weights * x) <= capacity:
                    break
    return x


def objective_function(x, values, weights, capacity):
    # On minimise l'opposé de la valeur totale (équivalent à maximiser la valeur)
    # Pénalité si la capacité est dépassée (sécurité, après réparation elle vaut 0)
    total_value = np.sum(values * x)
    total_weight = np.sum(weights * x)
    penalty = 1000 * max(0, total_weight - capacity)
    return -total_value + penalty


def sigmoid(v):
    return 1.0 / (1.0 + np.exp(-v))


def pso_knapsack(values, weights, capacity, num_particles, num_iterations,
                 inertia_weight_min, inertia_weight_max, cognitive_coeff, social_coeff,
                 velocity_min, velocity_max):
    n = len(values)

    # Initialiser les positions (binaires) et les vitesses (continues) aléatoirement
    particles_position = np.random.randint(0, 2, size=(num_particles, n))
    particles_position = np.array([repair(p, values, weights, capacity) for p in particles_position])
    particles_velocity = np.random.uniform(velocity_min, velocity_max, size=(num_particles, n))

    # Initialiser les meilleurs personnels
    personal_best_positions = particles_position.copy()
    personal_best_values = np.array([objective_function(p, values, weights, capacity)
                                     for p in particles_position])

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

            # Mise à jour de la vitesse (équation PSO classique)
            new_velocity = (inertia_weight * particles_velocity[i, :]
                            + cognitive_coeff * r1 * (personal_best_positions[i, :] - particles_position[i, :])
                            + social_coeff * r2 * (global_best_position - particles_position[i, :]))
            particles_velocity[i, :] = np.clip(new_velocity, velocity_min, velocity_max)

            # Mise à jour de la position binaire via la sigmoïde
            probabilities = sigmoid(particles_velocity[i, :])
            new_position = (np.random.rand(n) < probabilities).astype(int)
            particles_position[i, :] = repair(new_position, values, weights, capacity)

            # Mise à jour du meilleur personnel
            current_value = objective_function(particles_position[i, :], values, weights, capacity)
            if current_value < personal_best_values[i]:
                personal_best_values[i] = current_value
                personal_best_positions[i, :] = particles_position[i, :]

        # Mise à jour du meilleur global
        global_best_index = np.argmin(personal_best_values)
        if personal_best_values[global_best_index] < global_best_value:
            global_best_value = personal_best_values[global_best_index]
            global_best_position = personal_best_positions[global_best_index, :].copy()

        history.append(-global_best_value)

    best_solution = global_best_position
    best_value = np.sum(values * best_solution)
    best_weight = np.sum(weights * best_solution)
    return best_solution, best_value, best_weight, history


if __name__ == "__main__":
    np.random.seed(42)

    # Données de l'exemple de l'image : sac de 15 kg, 5 objets
    # objets : ($4, 12kg), ($2, 2kg), ($2, 1kg), ($1, 1kg), ($10, 4kg)
    values = np.array([4, 2, 2, 1, 10])
    weights = np.array([12, 2, 1, 1, 4])
    capacity = 15

    # Paramètres du PSO
    num_particles = 30
    num_iterations = 100
    inertia_weight_min = 0.4
    inertia_weight_max = 0.9
    cognitive_coeff = 2.0
    social_coeff = 2.0
    velocity_min, velocity_max = -4.0, 4.0

    best_solution, best_value, best_weight, history = pso_knapsack(
        values, weights, capacity, num_particles, num_iterations,
        inertia_weight_min, inertia_weight_max, cognitive_coeff, social_coeff,
        velocity_min, velocity_max)

    print("Objets choisis (1 = pris) :", best_solution)
    print("Indices des objets        :", np.where(best_solution == 1)[0].tolist())
    print("Valeur totale             :", best_value)
    print("Poids total               :", best_weight, "/", capacity)

    # Comparaison avec l'heuristique valeur/poids (glouton) de la diapositive
    order = np.argsort(-(values / weights))
    w, v, chosen = 0, 0, []
    for j in order:
        if w + weights[j] <= capacity:
            w += weights[j]
            v += values[j]
            chosen.append(int(j))
    print("Heuristique gloutonne     : objets", sorted(chosen), "valeur", v, "poids", w)