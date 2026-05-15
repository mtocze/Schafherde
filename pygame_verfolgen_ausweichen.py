import sys
import numpy as np
import pygame

from steuerungsverhalten import containment, evade, limit_vec, pursue, wander

WIDTH, HEIGHT = 960, 700
FPS = 60

BG_COLOR = (30, 100, 35)
PURSUER_COLOR = (250, 165, 35)
EVADER_COLOR = (90, 225, 120)
WANDER_COLOR = (110, 170, 250)
TRAIL_COLOR_P = (255, 200, 140)
TRAIL_COLOR_E = (170, 255, 185)
INFO_COLOR = (245, 245, 245)

PURSUER_RADIUS = 10
EVADER_RADIUS = 8

PURSUER_MAX_SPEED = 210.0
PURSUER_MAX_FORCE = 290.0
EVADER_MAX_SPEED = 230.0
EVADER_MAX_FORCE = 300.0
LOOK_AHEAD_GAIN = 0.95
PANIC_RADIUS = 180.0

WANDER_WEIGHT = 0.58
SIDE_STEP_WEIGHT = 0.75
EVADE_WEIGHT = 1.45

MARGIN = 18
CONTAINMENT_MARGIN = 90.0
CONTAINMENT_LOOK_AHEAD = 0.75
CONTAINMENT_WEIGHT = 1.15
WANDER_CIRCLE_DISTANCE = 125.0
WANDER_CIRCLE_RADIUS = 70.0
WANDER_ANGLE_CHANGE = 0.42


def clamp_pos(pos: np.ndarray) -> None:
    pos[0] = max(MARGIN, min(WIDTH - MARGIN, pos[0]))
    pos[1] = max(MARGIN, min(HEIGHT - MARGIN, pos[1]))


def damp_outward_velocity(pos: np.ndarray, vel: np.ndarray) -> None:
    if (pos[0] <= MARGIN and vel[0] < 0) or (pos[0] >= WIDTH - MARGIN and vel[0] > 0):
        vel[0] *= 0.15
    if (pos[1] <= MARGIN and vel[1] < 0) or (pos[1] >= HEIGHT - MARGIN and vel[1] > 0):
        vel[1] *= 0.15


def side_step(evader_pos: np.ndarray, pursuer_pos: np.ndarray, target: np.ndarray, max_force: float) -> np.ndarray:
    away = evader_pos - pursuer_pos
    dist = np.linalg.norm(away)
    if dist == 0 or dist > PANIC_RADIUS:
        return np.zeros(2)

    side = np.array([-away[1], away[0]], dtype=float) / dist
    if np.dot(target - evader_pos, side) < np.dot(target - evader_pos, -side):
        side *= -1

    strength = 1.0 - dist / PANIC_RADIUS
    return limit_vec(side * max_force * strength, max_force)


def limit_speed(vel: np.ndarray, vmax: float) -> None:
    speed = np.linalg.norm(vel)
    if speed > vmax and speed > 0:
        vel[:] = vel / speed * vmax


def to_int_pair(v: np.ndarray) -> tuple[int, int]:
    return int(v[0]), int(v[1])


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Schafherde - Verfolgen/Ausweichen (Pygame)")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 20)

    pursuer_pos = np.array([90.0, 90.0], dtype=float)
    pursuer_vel = np.array([0.0, 0.0], dtype=float)

    evader_pos = np.array([WIDTH - 160.0, HEIGHT * 0.5], dtype=float)
    evader_vel = np.array([0.0, 0.0], dtype=float)
    wander_angle = 0.0
    wander_target = evader_pos.copy()

    pursuer_trail: list[tuple[int, int]] = []
    evader_trail: list[tuple[int, int]] = []
    max_trail = 850

    bounds = (0.0, 0.0, float(WIDTH), float(HEIGHT))
    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        dist_pe = np.linalg.norm(pursuer_pos - evader_pos)
        evade_active = dist_pe <= PANIC_RADIUS

        evader_force = evade(
            evader_pos,
            evader_vel,
            pursuer_pos,
            pursuer_vel,
            EVADER_MAX_SPEED,
            EVADER_MAX_FORCE,
            LOOK_AHEAD_GAIN,
            PANIC_RADIUS,
        )
        wander_force, wander_angle, wander_target = wander(
            evader_pos,
            evader_vel,
            wander_angle,
            EVADER_MAX_SPEED,
            EVADER_MAX_FORCE,
            WANDER_CIRCLE_DISTANCE,
            WANDER_CIRCLE_RADIUS,
            WANDER_ANGLE_CHANGE,
            np.random.uniform(-1.0, 1.0),
        )
        evader_containment = containment(
            evader_pos,
            evader_vel,
            bounds,
            EVADER_MAX_SPEED,
            EVADER_MAX_FORCE,
            CONTAINMENT_LOOK_AHEAD,
            CONTAINMENT_MARGIN,
        )
        evader_acc = (
            EVADE_WEIGHT * evader_force
            + WANDER_WEIGHT * wander_force
            + SIDE_STEP_WEIGHT * side_step(evader_pos, pursuer_pos, wander_target, EVADER_MAX_FORCE)
            + CONTAINMENT_WEIGHT * evader_containment
        )
        evader_acc = limit_vec(evader_acc, EVADER_MAX_FORCE)

        pursuer_acc = pursue(
            pursuer_pos,
            pursuer_vel,
            evader_pos,
            evader_vel,
            PURSUER_MAX_SPEED,
            PURSUER_MAX_FORCE,
            LOOK_AHEAD_GAIN,
        )
        pursuer_containment = containment(
            pursuer_pos,
            pursuer_vel,
            bounds,
            PURSUER_MAX_SPEED,
            PURSUER_MAX_FORCE,
            CONTAINMENT_LOOK_AHEAD,
            CONTAINMENT_MARGIN,
        )
        pursuer_acc = limit_vec(pursuer_acc + CONTAINMENT_WEIGHT * pursuer_containment, PURSUER_MAX_FORCE)

        evader_vel = evader_vel + evader_acc * dt
        pursuer_vel = pursuer_vel + pursuer_acc * dt
        limit_speed(evader_vel, EVADER_MAX_SPEED)
        limit_speed(pursuer_vel, PURSUER_MAX_SPEED)

        evader_pos = evader_pos + evader_vel * dt
        pursuer_pos = pursuer_pos + pursuer_vel * dt
        clamp_pos(evader_pos)
        clamp_pos(pursuer_pos)
        damp_outward_velocity(evader_pos, evader_vel)
        damp_outward_velocity(pursuer_pos, pursuer_vel)

        evader_trail.append(to_int_pair(evader_pos))
        pursuer_trail.append(to_int_pair(pursuer_pos))
        if len(evader_trail) > max_trail:
            evader_trail.pop(0)
        if len(pursuer_trail) > max_trail:
            pursuer_trail.pop(0)

        screen.fill(BG_COLOR)

        pygame.draw.circle(screen, WANDER_COLOR, to_int_pair(wander_target), 6, 1)

        if len(pursuer_trail) > 1:
            pygame.draw.lines(screen, TRAIL_COLOR_P, False, pursuer_trail, 2)
        if len(evader_trail) > 1:
            pygame.draw.lines(screen, TRAIL_COLOR_E, False, evader_trail, 2)

        pygame.draw.circle(screen, PURSUER_COLOR, to_int_pair(pursuer_pos), PURSUER_RADIUS)
        pygame.draw.circle(screen, EVADER_COLOR, to_int_pair(evader_pos), EVADER_RADIUS)

        line1 = font.render("Verfolgen/Ausweichen - ESC beendet", True, INFO_COLOR)
        line2 = font.render(
            f"Verfolger: VERFOLGEN   Fliehender: {'AUSWEICHEN' if evade_active else 'WANDERN'}   Distanz: {dist_pe:6.1f}",
            True,
            INFO_COLOR,
        )
        line3 = font.render(
            f"Tempo Verfolger: {np.linalg.norm(pursuer_vel):6.1f} px/s   Tempo Fliehender: {np.linalg.norm(evader_vel):6.1f} px/s",
            True,
            INFO_COLOR,
        )
        screen.blit(line1, (16, 14))
        screen.blit(line2, (16, 40))
        screen.blit(line3, (16, 66))
        pygame.display.flip()

        keys = pygame.key.get_pressed()
        if keys[pygame.K_ESCAPE]:
            running = False

    pygame.quit()
    sys.exit(0)


if __name__ == "__main__":
    main()
