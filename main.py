import os
import pygame
from car import Car
from tracks import TRACKS, draw_start_finish
from genetic import next_generation
from ui import draw_sidebar

HEADLESS = False  # Set True jika ingin latihan tanpa window GUI
POP_SIZE = 50
MUTATION_RATE = 0.1
WIDTH, HEIGHT = 1100, 600
TRACK_WIDTH = 800

if HEADLESS:
    os.environ["SDL_VIDEODRIVER"] = "dummy"

pygame.init()
pygame.font.init()

screen = pygame.Surface((WIDTH, HEIGHT)) if HEADLESS else pygame.display.set_mode((WIDTH, HEIGHT))
if not HEADLESS:
    pygame.display.set_caption("AI Car Evolution - Modular Edition")

clock = pygame.time.Clock()
FONT = pygame.font.SysFont("Arial", 16)

def main():
    current_track_idx = 0
    active_track = TRACKS[current_track_idx]
    
    population = [Car(active_track["start"][0], active_track["start"][1], active_track["angle"]) for _ in range(POP_SIZE)]
    generation = 1
    sim_speed = 1
    running = True

    while running:
        if not HEADLESS:
            clock.tick(60)

        active_track["draw_func"](screen, WIDTH, HEIGHT)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN and not HEADLESS:
                if event.key == pygame.K_1: sim_speed = 1
                if event.key == pygame.K_2: sim_speed = 5
                if event.key == pygame.K_3: sim_speed = 10
                if event.key == pygame.K_4: sim_speed = 50

                if event.key == pygame.K_s:
                    best_car = max(population, key=lambda c: c.total_fitness)
                    best_car.brain.save_to_file("best_brain.json", generation, {
                        "track": active_track["name"],
                        "fitness": best_car.total_fitness,
                        "time_alive": best_car.time_alive,
                    })
                    print(f"[SUCCESS] Best AI saved: generation {generation}, fitness {best_car.total_fitness:.1f}")

                if event.key == pygame.K_l:
                    loaded = population[0].brain.load_from_file("best_brain.json")
                    if loaded is None:
                        print("[ERROR] AI file missing or invalid; population unchanged.")
                    else:
                        generation = loaded
                        for car in population:
                            car.brain.load_from_file("best_brain.json")
                            car.reset_for_track(active_track["start"], active_track["angle"])
                        print(f"[SUCCESS] AI loaded from generation {generation}.")

                if event.key == pygame.K_t:
                    current_track_idx = (current_track_idx + 1) % len(TRACKS)
                    active_track = TRACKS[current_track_idx]
                    for car in population:
                        car.reset_for_track(active_track["start"], active_track["angle"])

        for _ in range(sim_speed):
            for car in population:
                if car.alive:
                    car.think_and_drive(screen, TRACK_WIDTH, HEIGHT, active_track.get("wall_type", "black"))
            alive_count = sum(1 for car in population if car.alive)
            if alive_count == 0:
                break

        draw_start_finish(screen, active_track)
        if not HEADLESS:
            show_sensors = (sim_speed == 1)
            for car in population:
                car.draw(screen, draw_sensors=show_sensors)
            draw_sidebar(screen, population, generation, active_track["name"], sim_speed, start_x=800, width=300, height=600)
            info_text = [
                            f"Generasi: {generation} | Track: {active_track['name']}",
                            f"Mobil Hidup: {alive_count}/{POP_SIZE} | Speed: {sim_speed}x",
                            "[1-4] Speed  [T] Ganti Track  [S] Save AI  [L] Load AI"
                        ]
            for i, text in enumerate(info_text):
                txt_surface = FONT.render(text, True, (255, 255, 255))
                screen.blit(txt_surface, (15, 15 + i * 20))

            pygame.display.flip()

        if alive_count == 0:
            population = next_generation(population, POP_SIZE, MUTATION_RATE, active_track["start"], active_track["angle"])
            generation += 1

            if generation % 10 == 0:
                current_track_idx = (current_track_idx + 1) % len(TRACKS)
                active_track = TRACKS[current_track_idx]
                for car in population:
                    car.reset_for_track(active_track["start"], active_track["angle"])
                print(f"[INFO] Auto-switch ke {active_track['name']} untuk generasi {generation}")

    pygame.quit()

if __name__ == "__main__":
    main()