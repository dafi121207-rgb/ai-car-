import pygame

# Pastikan warna WALL_COLOR di sini sama persis dengan warna dinding di gambar PNG
WALL_COLOR = (50, 50, 50) 

# Load gambar track (Pastikan file PNG ada di folder yang sama)
def load_track_image(filename, width=800, height=600):
    try:
        img = pygame.image.load(filename)
        return pygame.transform.scale(img, (width, height))
    except (FileNotFoundError, pygame.error) as exc:
        print(f"[WARNING] Tidak dapat memuat {filename}: {exc}; menggunakan fallback.")
        return None

# Load gambar sirkuit
track_img_1 = load_track_image("track1.png")
track_img_2 = load_track_image("track2.png")
track_img_3 = load_track_image("track3.png")

# Fungsi Render Menggunakan Gambar
def draw_png_track_1(surface, width=800, height=600):
    if track_img_1:
        surface.blit(track_img_1, (0, 0))
    else:
        surface.fill(WALL_COLOR) # Fallback jika gambar hilang

def draw_png_track_2(surface, width=800, height=600):
    if track_img_2:
        surface.blit(track_img_2, (0, 0))
    else:
        surface.fill(WALL_COLOR)

def draw_png_track_3(surface, width=800, height=600):
    if track_img_3:
        surface.blit(track_img_3, (0, 0))
    else:
        surface.fill(WALL_COLOR)

def is_wall(color, wall_type):
    r, g, b = color[:3]
    if wall_type == "red_black":
        return r > 80 or g > 40
    if wall_type == "white":
        return r > 200 and g > 200 and b > 200
    if wall_type == "black":
        return r < 50 and g < 50 and b < 50
    if wall_type == "gold":
        return r > 220 and g > 170 and b < 60
    return False


def is_drivable(surface, x, y, wall_type):
    px, py = int(x), int(y)
    if not (0 <= px < surface.get_width() and 0 <= py < surface.get_height()):
        return False
    return not is_wall(surface.get_at((px, py)), wall_type)


def road_span(surface, point, across, wall_type, limit=220):
    left = right = 0
    for direction in (-1, 1):
        step = 0
        while step < limit:
            step += 2
            px = int(point.x + across.x * direction * step)
            py = int(point.y + across.y * direction * step)
            if not (0 <= px < surface.get_width() and 0 <= py < surface.get_height()):
                break
            if is_wall(surface.get_at((px, py)), wall_type):
                break
        if direction < 0:
            left = step
        else:
            right = step
    return left, right


def start_finish_points(track):
    x, y = track["start"]
    angle = pygame.math.Vector2(1, 0).rotate(track["angle"])
    return pygame.Vector2(x, y), angle, pygame.math.Vector2(-angle.y, angle.x)


def draw_start_finish(surface, track):
    start_end, angle, across = start_finish_points(track)
    left, right = road_span(surface, start_end, across, track.get("wall_type", "black"), limit=400)
    finish = start_end + angle * 24

    # Start and finish share spawn line; checker blocks keep both labels readable.
    left_point = start_end - across * left
    span = left + right
    block = max(4, span / 8)
    for index in range(8):
        a = left_point + across * (index * block)
        b = left_point + across * min((index + 1) * block, span)
        color = (30, 255, 70) if index % 2 == 0 else (255, 255, 255)
        pygame.draw.line(surface, (20, 20, 20), a, b, 11)
        pygame.draw.line(surface, color, a, b, 5)

    font = pygame.font.Font(None, 20)
    label = font.render("START / FINISH", True, (255, 255, 255))
    lx = max(2, min(round(start_end.x + 8), surface.get_width() - label.get_width() - 2))
    ly = max(2, min(round(start_end.y - 22), surface.get_height() - label.get_height() - 2))
    bg_rect = label.get_rect(topleft=(lx, ly)).inflate(6, 4)
    pygame.draw.rect(surface, (20, 20, 20), bg_rect)
    surface.blit(label, (lx, ly))


# Daftar Track dengan koordinat START khusus per sirkuit
TRACKS = [
    {"name": "PNG Track 1", "draw_func": draw_png_track_1, "start": (47, 497), "angle": 270, "wall_type": "red_black"},
    {"name": "PNG Track 2", "draw_func": draw_png_track_2, "start": (116, 428), "angle": -90, "wall_type": "black"},
    {"name": "PNG Track 3", "draw_func": draw_png_track_3, "start": (64, 67), "angle": 0, "wall_type": "gold"}
]