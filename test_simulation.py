import unittest

import numpy as np
import pygame

from car import Car
from nn import NeuralNetwork
from tracks import road_span


class ModelTests(unittest.TestCase):
    def test_save_and_load_preserve_weights(self):
        brain = NeuralNetwork()
        brain.forward([0.2] * 7)
        with open("_valid_brain_test.json", "w", encoding="utf-8") as handle:
            import json
            json.dump({
                "generation": 3,
                "w1": brain.w1.tolist(), "b1": brain.b1.tolist(),
                "w2": brain.w2.tolist(), "b2": brain.b2.tolist(),
                "w3": brain.w3.tolist(), "b3": brain.b3.tolist(),
            }, handle)
        try:
            restored = NeuralNetwork()
            self.assertEqual(restored.load_from_file("_valid_brain_test.json"), 3)
            np.testing.assert_array_equal(restored.w1, brain.w1)
        finally:
            import os
            os.remove("_valid_brain_test.json")

    def test_forward_output_is_bounded(self):
        brain = NeuralNetwork()
        output = brain.forward([0.5] * 7)
        self.assertTrue(-1.0 <= output <= 1.0)

    def test_load_rejects_invalid_data_without_partial_update(self):
        brain = NeuralNetwork()
        original = brain.w1.copy()
        with open("_invalid_brain_test.json", "w", encoding="utf-8") as handle:
            handle.write('{"w1": [[1]]}')
        try:
            self.assertIsNone(brain.load_from_file("_invalid_brain_test.json"))
            np.testing.assert_array_equal(brain.w1, original)
        finally:
            import os
            os.remove("_invalid_brain_test.json")


class CarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((1, 1))

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_reset_clears_episode_state_and_sensors(self):
        car = Car(10, 10)
        car.time_alive = 12
        car.total_fitness = 34
        car.sensors = [1] * 7
        car.reset_for_track((30, 40), 90)
        self.assertEqual((car.x, car.y, car.angle), (30.0, 40.0, 90.0))
        self.assertEqual(car.time_alive, 0)
        self.assertEqual(car.total_fitness, 0.0)
        self.assertEqual(car.sensors, [car.max_sensor_dist] * 7)

    def test_car_dies_when_sensor_leaves_surface(self):
        car = Car(79, 40, 0)
        surface = pygame.Surface((80, 80))
        surface.fill((255, 255, 255))
        car.cast_sensors(surface, 80, 80, "black")
        self.assertFalse(car.alive)

    def test_car_dies_when_touching_black_wall(self):
        car = Car(30, 40, 0)
        surface = pygame.Surface((80, 80))
        surface.fill((255, 255, 255))
        pygame.draw.rect(surface, (0, 0, 0), (35, 35, 10, 10))
        car.cast_sensors(surface, 80, 80, "black")
        self.assertFalse(car.alive)

    def test_road_span_measures_left_and_right_from_start_point(self):
        surface = pygame.Surface((200, 100))
        surface.fill((255, 255, 255))
        pygame.draw.rect(surface, (0, 0, 0), (0, 0, 20, 100))
        pygame.draw.rect(surface, (0, 0, 0), (180, 0, 20, 100))
        left, right = road_span(
            surface, pygame.Vector2(50, 50), pygame.Vector2(1, 0), "black", limit=400
        )
        self.assertEqual((left, right), (32, 130))

    def test_start_finish_crossing_marks_lap_complete(self):
        car = Car(100, 100, 0)
        car.reset_for_track((100, 100), 0)
        car.distance_traveled = 500
        car.armed = True
        car.x, car.y = 103, 100
        car.check_lap_crossing(97, 100)
        self.assertTrue(car.lap_complete)
        self.assertFalse(car.alive)
        self.assertGreater(car.total_fitness, 0)


if __name__ == "__main__":
    unittest.main()
