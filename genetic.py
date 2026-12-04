import copy
import numpy as np

from car import Car
from nn import NeuralNetwork


def calculate_fitness(car):
    return car.total_fitness


def mutate_matrix(matrix, mutation_rate=0.1, mutation_scale=0.1):
    mask = np.random.rand(*matrix.shape) < mutation_rate
    if mask.any():
        noise = np.random.normal(0, mutation_scale, size=matrix.shape)
        matrix[mask] += noise[mask]


def crossover(parent_a_nn, parent_b_nn, mutation_rate=0.1):
    child_nn = NeuralNetwork(
        input_size=parent_a_nn.input_size,
        hidden1=parent_a_nn.hidden1,
        hidden2=parent_a_nn.hidden2,
        output_size=parent_a_nn.output_size,
    )
    for attr in ("w1", "b1", "w2", "b2", "w3", "b3"):
        a = getattr(parent_a_nn, attr)
        b = getattr(parent_b_nn, attr)
        assert a.shape == b.shape, f"shape mismatch in {attr}"
        mask = np.random.rand(*a.shape) > 0.5
        child_mat = np.where(mask, a, b)
        setattr(child_nn, attr, child_mat)
    for attr in ("w1", "b1", "w2", "b2", "w3", "b3"):
        mutate_matrix(getattr(child_nn, attr), mutation_rate=mutation_rate, mutation_scale=0.1)
    return child_nn


def next_generation(old_population, pop_size=50, mutation_rate=0.1, start_pos=(110, 300), start_angle=0):
    sorted_cars = sorted(old_population, key=calculate_fitness, reverse=True)
    new_population = []

    # Elitism: top 10% clones
    num_elites = max(1, int(pop_size * 0.1))
    for i in range(num_elites):
        elite_car = Car(*start_pos, start_angle)
        elite_car.brain = copy.deepcopy(sorted_cars[i].brain)
        new_population.append(elite_car)

    # Mating pool: top 30%
    mating_pool_size = max(2, int(pop_size * 0.3))
    mating_pool = sorted_cars[:mating_pool_size]
    mating_fitness = np.array([max(calculate_fitness(c), 1e-6) for c in mating_pool])
    probs = mating_fitness / mating_fitness.sum()

    while len(new_population) < pop_size:
        a_idx, b_idx = np.random.choice(len(mating_pool), size=2, p=probs, replace=True)
        child_car = Car(*start_pos, start_angle)
        child_car.brain = crossover(mating_pool[a_idx].brain, mating_pool[b_idx].brain, mutation_rate)
        new_population.append(child_car)

    return new_population
