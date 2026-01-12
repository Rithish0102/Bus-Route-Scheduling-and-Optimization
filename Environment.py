import os
import pygame

# ===================== Config =====================
WIDTH, HEIGHT, FPS = 800, 800, 60
BLACK, WHITE = (0, 0, 0), (255, 255, 255)
FALLBACK_BUS_COLOR = (255, 0, 0)
FALLBACK_PASSENGER_COLOR = (0, 0, 255)

# ===================== Setup =====================
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bus Route Planning System")
clock = pygame.time.Clock()

# ===================== Helper: Load Images =====================
def load_image(filename, fallback_size, fallback_color):
    """Load image with graceful fallback to colored rectangle."""
    if os.path.exists(filename):
        try:
            img = pygame.image.load(filename).convert_alpha()
            img = pygame.transform.smoothscale(img, fallback_size)
            return img
        except Exception as e:
            print(f"Warning: could not load image '{filename}': {e}")
    surf = pygame.Surface(fallback_size, pygame.SRCALPHA)
    pygame.draw.rect(surf, fallback_color, surf.get_rect(), border_radius=6)
    return surf

# ===================== Routes =====================
routes = [
    [(100, 100), (350, 100)], [(350, 100), (350, 200)], [(350, 200), (500, 200)],
    [(500, 200), (500, 400)], [(500, 400), (650, 400)], [(650, 400), (650, 500)],
    [(650, 500), (550, 500)], [(550, 500), (550, 700)], [(550, 700), (350, 700)],
    [(350, 700), (350, 500)], [(350, 500), (100, 500)], [(100, 500), (100, 400)],
    [(100, 400), (200, 400)], [(200, 400), (200, 200)], [(200, 200), (450, 200)],
    [(450, 200), (450, 300)], [(450, 300), (550, 300)], [(550, 300), (550, 500)],
    [(550, 500), (450, 500)], [(450, 500), (450, 300)]
]

# ===================== Load Images =====================
bus_img = load_image("bus.png", (36, 36), FALLBACK_BUS_COLOR)
passenger_img = load_image("passenger.png", (26, 26), FALLBACK_PASSENGER_COLOR)

# ===================== Passenger Locations =====================
passenger_locations = [(100, 390), (390, 190), (500, 500), (200, 600)]

# ===================== Main Loop =====================
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill(WHITE)

    # Draw routes
    for start, end in routes:
        pygame.draw.line(screen, BLACK, start, end, 5)

    # Draw Bus (use image)
    screen.blit(bus_img, (100, 90))  # bus positioned near start of route

    # Draw Passengers (use image)
    for loc in passenger_locations:
        screen.blit(passenger_img, (loc[0], loc[1]))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
