import math

import pygame

from nn import NeuralNetwork
from tracks import is_drivable

CAR_COLOR = (255, 50, 50)
SENSOR_COLOR = (0, 255, 0)


class Car:
    def __init__(self, x, y, angle=0):
        self.x = float(x)
        self.y = float(y)
        self.angle = float(angle)
        self.start_xy = (self.x, self.y)
        self.start_angle = self.angle
        self.start_forward = (math.cos(math.radians(self.angle)), math.sin(math.radians(self.angle)))
        self.speed = 3
        self.rotation_speed = 5
        self.alive = True
        self.time_alive = 0
        self.total_fitness = 0.0
        self.distance_traveled = 0.0
        self.steering_effort = 0.0
        self.lap_complete = False
        self.armed = False
        self.visited = set()
        self.sensor_angles = [-75, -50, -25, 0, 25, 50, 75]
        self.max_sensor_dist = 220
        self.sensors = [self.max_sensor_dist] * len(self.sensor_angles)
        self.brain = NeuralNetwork(input_size=7, hidden1=12, hidden2=12, output_size=1)

        try:
            self.original_image = pygame.image.load("car.png").convert_alpha()
            self.original_image = pygame.transform.scale(self.original_image, (25, 14))
        except (FileNotFoundError, pygame.error):
            self.original_image = None

    def reset_for_track(self, start_pos, start_angle=0):
        self.x, self.y = map(float, start_pos)
        self.angle = float(start_angle)
        self.start_xy = (self.x, self.y)
        self.start_angle = self.angle
        self.start_forward = (math.cos(math.radians(self.start_angle)), math.sin(math.radians(self.start_angle)))
        self.lap_complete = False
        self.armed = False
        self.track_width = 48
        self.start_forward = (math.cos(math.radians(self.start_angle)), math.sin(math.radians(self.start_angle)))
        self.alive = True
        self.time_alive = 0
        self.total_fitness = 0.0
        self.distance_traveled = 0.0
        self.steering_effort = 0.0
        self.lap_complete = False
        self.armed = False
        self.visited = set()
        self.sensors = [self.max_sensor_dist] * len(self.sensor_angles)

    def think_and_drive(self, track_surface, width=800, height=600, wall_type="red_black"):
        if not self.alive:
            return

        if self.time_alive >= 2000 or not (0 <= self.x < width and 0 <= self.y < height):
            self.alive = False
            return

        previous_x, previous_y = self.x, self.y
        self.cast_sensors(track_surface, width, height, wall_type)
        if not self.alive:
            return

        normalized_inputs = [1.0 - (dist / self.max_sensor_dist) for dist in self.sensors]
        steer_decision = float(self.brain.forward(normalized_inputs))
        self.angle += steer_decision * self.rotation_speed
        rad = math.radians(self.angle)
        self.x += math.cos(rad) * self.speed
        self.y += math.sin(rad) * self.speed
        self.check_lap_crossing(previous_x, previous_y)
        self.update_progress(track_surface, wall_type)
        self.time_alive += 1
        self.distance_traveled += self.speed
        self.steering_effort += abs(steer_decision)

        # Reward exploring distinct road cells, instead of merely staying alive.
        forward_clearance = self.sensors[len(self.sensors) // 2] / self.max_sensor_dist
        self.total_fitness += 0.1 + 0.25 * forward_clearance - 0.05 * abs(steer_decision)

    def check_lap_crossing(self, previous_x, previous_y):
        if not hasattr(self, "start_xy"):
            return
        sx, sy = self.start_xy
        start_rad = math.radians(self.start_angle)
        forward = (math.cos(start_rad), math.sin(start_rad))
        side = (self.x - sx) * forward[0] + (self.y - sy) * forward[1]
        previous_side = (previous_x - sx) * forward[0] + (previous_y - sy) * forward[1]
        lateral = abs((self.x - sx) * -forward[1] + (self.y - sy) * forward[0])
        if self.armed and previous_side < 0 <= side and lateral <= 28:
            self.lap_complete = True
            self.total_fitness += 1000.0
            self.alive = False
        elif self.distance_traveled > 400 and (abs(side) > 14 or lateral > 36):
            self.armed = True

    def update_progress(self, track_surface, wall_type):
        # Reward exploring distinct road cells, instead of merely staying alive.
        cell = (int(self.x // 24), int(self.y // 24))
        if is_drivable(track_surface, self.x, self.y, wall_type) and cell not in self.visited:
            self.visited.add(cell)
            self.total_fitness += 4.0

    def cast_sensors(self, track_surface, width, height, wall_type):
        for i, rel_angle in enumerate(self.sensor_angles):
            abs_angle = math.radians(self.angle + rel_angle)
            dist = 0
            while dist < self.max_sensor_dist:
                dist += 5
                px = int(self.x + math.cos(abs_angle) * dist)
                py = int(self.y + math.sin(abs_angle) * dist)

                # Canvas edge acts like a wall for sensors; the car still dies when its center leaves.
                if px < 0 or px >= width or py < 0 or py >= height:
                    break

                r, g, b = track_surface.get_at((px, py))[:3]
                if wall_type == "red_black":
                    hit_wall = r > 80 or g > 40
                elif wall_type == "white":
                    hit_wall = r > 200 and g > 200 and b > 200
                elif wall_type == "black":
                    hit_wall = r < 50 and g < 50 and b < 50
                elif wall_type == "gold":
                    hit_wall = r > 220 and g > 170 and b < 60
                else:
                    hit_wall = False

                if hit_wall:
                    break

            self.sensors[i] = min(dist, self.max_sensor_dist)
            if dist <= 5:
                self.alive = False

    def draw(self, surface, draw_sensors=True):
        if not self.alive:
            return
        if draw_sensors:
            for i, rel_angle in enumerate(self.sensor_angles):
                abs_angle = math.radians(self.angle + rel_angle)
                dist = self.sensors[i]
                end_x = self.x + math.cos(abs_angle) * dist
                end_y = self.y + math.sin(abs_angle) * dist
                pygame.draw.line(surface, SENSOR_COLOR, (self.x, self.y), (end_x, end_y), 1)

        if self.original_image:
            rotated_image = pygame.transform.rotate(self.original_image, -self.angle)
            new_rect = rotated_image.get_rect(center=(int(self.x), int(self.y)))
            surface.blit(rotated_image, new_rect.topleft)
        else:
            pygame.draw.circle(surface, CAR_COLOR, (int(self.x), int(self.y)), 8)
