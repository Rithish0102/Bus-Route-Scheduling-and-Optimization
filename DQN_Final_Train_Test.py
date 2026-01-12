import pygame
import random
import numpy as np
import tensorflow as tf
from collections import deque

# ===================== Constants =====================
WIDTH, HEIGHT, FPS = 800, 800, 60
BLACK, WHITE, RED, BLUE = (0, 0, 0), (255, 255, 255), (255, 0, 0), (0, 0, 255)

# DQN Hyperparameters
DQN_LEARNING_RATE = 0.001
DQN_DISCOUNT_FACTOR = 0.95
DQN_EXPLORATION_PROB = 0.1
DQN_MEMORY_SIZE = 2000
DQN_BATCH_SIZE = 32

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

# ===================== Passenger Class =====================
class Passenger(pygame.sprite.Sprite):
    def __init__(self, x, y, route_index):
        super().__init__()
        self.image = pygame.Surface((20, 20))
        self.image.fill(BLUE)
        self.rect = self.image.get_rect(center=(x, y))
        self.route_index = route_index
        self.picked_up = False

    def update(self):
        if self.picked_up:
            self.kill()

# ===================== Bus Class =====================
class Bus(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((25, 25))
        self.image.fill(RED)
        self.rect = self.image.get_rect(center=(x, y))
        self.route_index = 0
        self.state = 0
        self.model = self.build_model()

    def build_model(self):
        model = tf.keras.Sequential([
            tf.keras.layers.Input(shape=(4,)),
            tf.keras.layers.Dense(64, activation='relu'),
            tf.keras.layers.Dense(32, activation='relu'),
            tf.keras.layers.Dense(len(routes), activation='linear')
        ])
        optimizer = tf.keras.optimizers.Adam(learning_rate=DQN_LEARNING_RATE)
        model.compile(optimizer=optimizer, loss='mse')
        return model

    def move_towards_point(self, target_point):
        # Increased bus speed for faster coverage
        dx, dy = target_point[0] - self.rect.centerx, target_point[1] - self.rect.centery
        distance = np.sqrt(dx ** 2 + dy ** 2)
        if distance > 0:
            dx, dy = dx / distance, dy / distance
            self.rect.centerx += dx * 8
            self.rect.centery += dy * 8

    def move_along_route(self):
        global reward_points
        target_point = routes[self.route_index][1]

        # Move to next route point when close enough
        if abs(self.rect.centerx - target_point[0]) < 5 and abs(self.rect.centery - target_point[1]) < 5:
            self.route_index = (self.route_index + 1) % len(routes)
            target_point = routes[self.route_index][1]

        self.move_towards_point(target_point)

        # Base step penalty
        reward = -0.01

        # Passenger pickup detection
        nearby_passengers = pygame.sprite.spritecollide(self, passengers, False)
        for passenger in nearby_passengers:
            if not passenger.picked_up:
                reward += 2
                passenger.picked_up = True
        reward = round(reward, 3) 
        reward_points += reward        
        # Update Q-values
        state = np.array([[self.state, self.route_index, 0, 0]])
        next_state = np.array([[self.state, self.route_index, 0, 0]])
        self.update_q_values(state, self.route_index, reward, next_state, False)

        print(f"Route: {self.route_index:02d} | Reward: {reward:.2f} | Total Score: {reward_points}")

    def update_q_values(self, state, action, reward, next_state, done):
        target = reward
        if not done:
            target += DQN_DISCOUNT_FACTOR * np.amax(self.model.predict(next_state, verbose=0)[0])
        target_f = self.model.predict(state, verbose=0)
        target_f[0][action] = target
        self.model.fit(state, target_f, epochs=1, verbose=0)

# ===================== Helper Functions =====================
def generate_passengers():
    passengers.empty()
    for i, (start, end) in enumerate(routes):
        if i == 0:
            continue
        rand_x = random.uniform(min(start[0], end[0]), max(start[0], end[0]))
        rand_y = random.uniform(min(start[1], end[1]), max(start[1], end[1]))
        passenger = Passenger(rand_x, rand_y, i)
        passengers.add(passenger)
        all_sprites.add(passenger)

# ===================== Initialization =====================
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bus Route DQN Simulation")
clock = pygame.time.Clock()

bus = Bus(100, 100)
passengers = pygame.sprite.Group()
all_sprites = pygame.sprite.Group(bus)
generate_passengers()

reward_points = 0
picked_up_count = 0
total_passengers = len(passengers)

# ===================== Limits =====================
MAX_FRAMES = 1000       # stops after ~13 seconds
bus_energy = 500       # total bus energy, decreases per move

# ===================== Main Game Loop =====================
running = True
frame_count = 0

while running and frame_count < MAX_FRAMES and bus_energy > 0:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    bus.move_along_route()
    bus_energy -= 1  # reduce energy each frame

    # Check for pickups
    collided = pygame.sprite.spritecollide(bus, passengers, dokill=True)
    for passenger in collided:
        passenger.picked_up = True
        picked_up_count += 1

    # ✅ Stop if all passengers picked or energy/time runs out
    if len(passengers) == 0:
        print("\n✅ All passengers picked up early!")
        running = False
        break
    elif bus_energy <= 0:
        print("\n⚡ Bus ran out of energy! Ending simulation...")
        running = False
        break
    elif frame_count >= MAX_FRAMES:
        print("\n⏱️ Time limit reached! Ending simulation...")
        running = False
        break

    all_sprites.update()
    screen.fill(WHITE)
    for start, end in routes:
        pygame.draw.line(screen, BLACK, start, end, 5)
    all_sprites.draw(screen)

    pygame.display.flip()
    clock.tick(FPS)
    frame_count += 1

pygame.quit()

# ===================== Final Results =====================
if total_passengers > 0:
    accuracy = (picked_up_count / total_passengers) * 100
else:
    accuracy = 0

print("\n===== Simulation Results =====")
print(f"Total Reward Points (Score): {reward_points}")
print(f"Passengers Picked Up: {picked_up_count}/{total_passengers}")
print(f"Accuracy: {accuracy:.2f}%")
print(f"Frames Run: {frame_count}, Bus Energy Left: {bus_energy}")
print("=================================")
print("✅ Simulation terminated safely (time or energy limit).")
