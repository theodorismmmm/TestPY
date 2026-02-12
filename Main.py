# Ball falling and bouncing with gravity + simple collision physics (Pygame)
# pip install pygame

import math
import pygame

# ---------- Simulation settings (SI units) ----------
g = 9.81                 # m/s^2
restitution = 0.82       # coefficient of restitution (0..1)
mu = 0.08                # horizontal friction factor on bounce (0..1)
air_drag = 0.02          # linear drag (1/s), set 0.0 to disable

# ---------- World-to-screen mapping ----------
PPM = 120.0              # pixels per meter
WIDTH, HEIGHT = 900, 600

floor_y_m = 0.6          # floor height above "bottom of window" in meters (visual margin)

# ---------- Ball properties ----------
radius_m = 0.18
mass = 0.5               # kg (not used in this simple model)
pos = pygame.Vector2(2.0, 3.8)   # meters; y increases upward in world coords
vel = pygame.Vector2(2.2, 0.0)   # m/s

# ---------- Pygame init ----------
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 22)

def world_to_screen(p_m: pygame.Vector2) -> tuple[int, int]:
    # World origin: bottom-left of window.
    # Convert meters to pixels; screen y grows downward, world y grows upward.
    x_px = int(p_m.x * PPM)
    y_px = int(HEIGHT - (p_m.y * PPM))
    return x_px, y_px

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

running = True
paused = False

# Use fixed-timestep integration for stability
dt_fixed = 1.0 / 240.0
accum = 0.0

# Floor in world coords (meters), measured from bottom
floor_y = floor_y_m

while running:
    # Real elapsed time
    dt_real = clock.tick(120) / 1000.0
    dt_real = clamp(dt_real, 0.0, 0.05)
    if not paused:
        accum += dt_real

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                paused = not paused
            elif event.key == pygame.K_r:
                pos = pygame.Vector2(2.0, 3.8)
                vel = pygame.Vector2(2.2, 0.0)

    # -------- Physics step(s) --------
    while accum >= dt_fixed and not paused:
        dt = dt_fixed

        # Forces/accelerations
        # Gravity downward: -g in world y
        acc = pygame.Vector2(0.0, -g)

        # Linear air drag: a = -k * v
        if air_drag > 0.0:
            acc += (-air_drag) * vel

        # Semi-implicit Euler integration (stable for gravity)
        vel += acc * dt
        pos += vel * dt

        # Collision with floor (infinite plane at y = floor_y)
        # Ball rests when its bottom touches: pos.y - radius = floor_y
        penetration = (floor_y + radius_m) - pos.y
        if penetration > 0.0:
            # Move ball out of floor
            pos.y += penetration

            # Only bounce if moving downward (negative vy)
            if vel.y < 0.0:
                vel.y = -restitution * vel.y

                # Simple tangential friction on bounce
                vel.x *= (1.0 - mu)

                # Prevent micro-bouncing near rest
                if abs(vel.y) < 0.05:
                    vel.y = 0.0

        # Collision with left/right walls (optional)
        left_x = radius_m
        right_x = (WIDTH / PPM) - radius_m
        if pos.x < left_x:
            pos.x = left_x
            if vel.x < 0:
                vel.x = -restitution * vel.x
        elif pos.x > right_x:
            pos.x = right_x
            if vel.x > 0:
                vel.x = -restitution * vel.x

        accum -= dt

    # -------- Render --------
    screen.fill((18, 18, 22))

    # Floor line
    floor_screen_y = world_to_screen(pygame.Vector2(0.0, floor_y))[1]
    pygame.draw.line(screen, (220, 220, 220), (0, floor_screen_y), (WIDTH, floor_screen_y), 3)

    # Ball
    ball_px = world_to_screen(pos)
    pygame.draw.circle(screen, (80, 190, 255), ball_px, int(radius_m * PPM))
    pygame.draw.circle(screen, (20, 40, 50), ball_px, int(radius_m * PPM), 2)

    # HUD
    txt = f"g={g:.2f} m/s²  e={restitution:.2f}  drag={air_drag:.2f}  (SPACE pause, R reset)"
    screen.blit(font.render(txt, True, (230, 230, 230)), (10, 10))
    txt2 = f"pos=({pos.x:.2f}, {pos.y:.2f}) m  vel=({vel.x:.2f}, {vel.y:.2f}) m/s"
    screen.blit(font.render(txt2, True, (230, 230, 230)), (10, 34))

    pygame.display.flip()

pygame.quit()
