import sys
import random
import numpy as np
import pygame

from steuerungsverhalten import arrive, containment, flee, limit_vec

WIDTH, HEIGHT = 960, 700
FPS = 60

BG_COLOR = (24, 110, 40)
SHEEP_COLOR = (240, 240, 240)
THREAT_COLOR = (230, 70, 70)
TARGET_COLOR = (20, 20, 20)
TRAIL_COLOR_SHEEP = (150, 190, 255)
TRAIL_COLOR_THREAT = (255, 140, 140)
PANIC_COLOR = (240, 90, 90)

SHEEP_RADIUS = 8
THREAT_RADIUS = 10
PANIC_RADIUS = 160.0

SHEEP_MAX_SPEED = 200.0
SHEEP_MAX_FORCE = 320.0
FLEE_WEIGHT = 1.7
ARRIVE_SLOW_RADIUS = 180.0
TARGET_RADIUS = 28.0

THREAT_MAX_SPEED = 120.0
THREAT_MAX_FORCE = 130.0
THREAT_SLOW_RADIUS = 180.0
THREAT_TARGET_RADIUS = 80.0
CONTAINMENT_MARGIN = 90.0
CONTAINMENT_LOOK_AHEAD = 0.75
CONTAINMENT_WEIGHT = 1.15

MARGIN = 28


def clamp_pos(pos: np.ndarray) -> None:
    pos[0] = max(MARGIN, min(WIDTH - MARGIN, pos[0]))
    pos[1] = max(MARGIN, min(HEIGHT - MARGIN, pos[1]))


def damp_outward_velocity(pos: np.ndarray, vel: np.ndarray) -> None:
    if (pos[0] <= MARGIN and vel[0] < 0) or (pos[0] >= WIDTH - MARGIN and vel[0] > 0):
        vel[0] *= 0.15
    if (pos[1] <= MARGIN and vel[1] < 0) or (pos[1] >= HEIGHT - MARGIN and vel[1] > 0):
        vel[1] *= 0.15


def random_point() -> np.ndarray:
    return np.array(
        [
            random.uniform(MARGIN * 3, WIDTH - MARGIN * 3),
            random.uniform(MARGIN * 3, HEIGHT - MARGIN * 3),
        ],
        dtype=float,
    )


def to_int_pair(v: np.ndarray) -> tuple[int, int]:
    return int(v[0]), int(v[1])


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Schafherde - Suchen/Fliehen (Pygame)")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 20)

    sheep_pos = np.array([110.0, 130.0], dtype=float)
    sheep_vel = np.array([0.0, 0.0], dtype=float)

    target = np.array([WIDTH - 130.0, HEIGHT - 150.0], dtype=float)

    threat_pos = np.array([WIDTH * 0.65, HEIGHT * 0.35], dtype=float)
    angle = random.uniform(0, 2 * np.pi)
    threat_vel = np.array([np.cos(angle), np.sin(angle)], dtype=float) * THREAT_MAX_SPEED
    threat_target = random_point()

    sheep_trail: list[tuple[int, int]] = []
    threat_trail: list[tuple[int, int]] = []
    max_trail = 1400
    bounds = (0.0, 0.0, float(WIDTH), float(HEIGHT))

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                target = np.array(pygame.mouse.get_pos(), dtype=float)

        if np.linalg.norm(threat_pos - threat_target) < THREAT_TARGET_RADIUS:
            threat_target = random_point()

        threat_acc = arrive(
            threat_pos,
            threat_vel,
            threat_target,
            THREAT_MAX_SPEED,
            THREAT_MAX_FORCE,
            THREAT_SLOW_RADIUS,
        )
        threat_acc = threat_acc + CONTAINMENT_WEIGHT * containment(
            threat_pos,
            threat_vel,
            bounds,
            THREAT_MAX_SPEED,
            THREAT_MAX_FORCE,
            CONTAINMENT_LOOK_AHEAD,
            CONTAINMENT_MARGIN,
        )
        threat_acc = limit_vec(threat_acc, THREAT_MAX_FORCE)
        threat_vel = threat_vel + threat_acc * dt
        threat_vel = limit_vec(threat_vel, THREAT_MAX_SPEED)
        threat_pos = threat_pos + threat_vel * dt
        clamp_pos(threat_pos)

        dist_to_target = np.linalg.norm(sheep_pos - target)
        if dist_to_target < TARGET_RADIUS:
            target = random_point()
            dist_to_target = np.linalg.norm(sheep_pos - target)

        f_seek = arrive(
            sheep_pos,
            sheep_vel,
            target,
            SHEEP_MAX_SPEED,
            SHEEP_MAX_FORCE,
            ARRIVE_SLOW_RADIUS,
        )
        f_flee = flee(sheep_pos, sheep_vel, threat_pos, SHEEP_MAX_SPEED, SHEEP_MAX_FORCE, PANIC_RADIUS)
        sheep_acc = f_seek + FLEE_WEIGHT * f_flee + CONTAINMENT_WEIGHT * containment(
            sheep_pos,
            sheep_vel,
            bounds,
            SHEEP_MAX_SPEED,
            SHEEP_MAX_FORCE,
            CONTAINMENT_LOOK_AHEAD,
            CONTAINMENT_MARGIN,
        )
        sheep_acc = limit_vec(sheep_acc, SHEEP_MAX_FORCE)
        dist_to_threat = np.linalg.norm(sheep_pos - threat_pos)
        is_fleeing = dist_to_threat <= PANIC_RADIUS
        mode_text = "FLIEHEN" if is_fleeing else "SUCHEN"

        sheep_vel = sheep_vel + sheep_acc * dt
        sheep_vel = limit_vec(sheep_vel, SHEEP_MAX_SPEED)
        sheep_pos = sheep_pos + sheep_vel * dt
        clamp_pos(sheep_pos)
        damp_outward_velocity(sheep_pos, sheep_vel)
        speed = np.linalg.norm(sheep_vel)

        sheep_trail.append(to_int_pair(sheep_pos))
        threat_trail.append(to_int_pair(threat_pos))
        if len(sheep_trail) > max_trail:
            sheep_trail.pop(0)
        if len(threat_trail) > max_trail:
            threat_trail.pop(0)

        screen.fill(BG_COLOR)

        if len(sheep_trail) > 1:
            pygame.draw.lines(screen, TRAIL_COLOR_SHEEP, False, sheep_trail, 2)
        if len(threat_trail) > 1:
            pygame.draw.lines(screen, TRAIL_COLOR_THREAT, False, threat_trail, 2)

        pygame.draw.circle(screen, PANIC_COLOR, to_int_pair(threat_pos), int(PANIC_RADIUS), 1)
        pygame.draw.circle(screen, TARGET_COLOR, to_int_pair(target), int(TARGET_RADIUS), 1)
        pygame.draw.circle(screen, TARGET_COLOR, to_int_pair(target), 9, 2)
        pygame.draw.line(
            screen,
            TARGET_COLOR,
            (int(target[0]) - 7, int(target[1])),
            (int(target[0]) + 7, int(target[1])),
            2,
        )
        pygame.draw.line(
            screen,
            TARGET_COLOR,
            (int(target[0]), int(target[1]) - 7),
            (int(target[0]), int(target[1]) + 7),
            2,
        )

        pygame.draw.circle(screen, THREAT_COLOR, to_int_pair(threat_pos), THREAT_RADIUS)
        pygame.draw.circle(screen, SHEEP_COLOR, to_int_pair(sheep_pos), SHEEP_RADIUS)

        line1 = font.render(
            "Suchen/Fliehen - LMT setzt Ziel, Ziel springt bei Ankunft weiter, ESC beendet",
            True,
            (250, 250, 250),
        )
        line2 = font.render(
            f"Modus: {mode_text}   Distanz Bedrohung: {dist_to_threat:6.1f}   Distanz Ziel: {dist_to_target:6.1f}",
            True,
            (250, 250, 250),
        )
        line3 = font.render(
            f"Tempo Schaf: {speed:6.1f} px/s   Tempo Bedrohung: {np.linalg.norm(threat_vel):6.1f} px/s",
            True,
            (250, 250, 250),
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
