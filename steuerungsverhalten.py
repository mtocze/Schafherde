import numpy as np


def limit_vec(v: np.ndarray, vmax: float) -> np.ndarray:
    n = np.linalg.norm(v)
    if n == 0 or n <= vmax:
        return v
    return v / n * vmax


def seek(pos: np.ndarray, vel: np.ndarray, target: np.ndarray, max_speed: float, max_force: float) -> np.ndarray:
    desired = target - pos
    dist = np.linalg.norm(desired)
    if dist == 0:
        return np.zeros(2)
    desired = desired / dist * max_speed
    steer = desired - vel
    return limit_vec(steer, max_force)


def arrive(
    pos: np.ndarray,
    vel: np.ndarray,
    target: np.ndarray,
    max_speed: float,
    max_force: float,
    slow_radius: float,
) -> np.ndarray:
    to_target = target - pos
    dist = np.linalg.norm(to_target)
    if dist == 0:
        return np.zeros(2)
    desired_dir = to_target / dist
    speed = max_speed if dist >= slow_radius else max_speed * (dist / slow_radius)
    desired = desired_dir * speed
    steer = desired - vel
    return limit_vec(steer, max_force)


def flee(pos: np.ndarray, vel: np.ndarray, threat: np.ndarray, max_speed: float, max_force: float, panic_radius: float) -> np.ndarray:
    away = pos - threat
    dist = np.linalg.norm(away)
    if dist == 0 or dist > panic_radius:
        return np.zeros(2)
    desired = away / dist * max_speed
    steer = desired - vel
    return limit_vec(steer, max_force)


def pursue(
    pursuer_pos: np.ndarray,
    pursuer_vel: np.ndarray,
    target_pos: np.ndarray,
    target_vel: np.ndarray,
    max_speed: float,
    max_force: float,
    look_ahead_gain: float,
) -> np.ndarray:
    to_target = target_pos - pursuer_pos
    dist = np.linalg.norm(to_target)
    t = look_ahead_gain * dist / (max_speed + 1e-9)
    future_target = target_pos + target_vel * t
    return seek(pursuer_pos, pursuer_vel, future_target, max_speed, max_force)


def evade(
    evader_pos: np.ndarray,
    evader_vel: np.ndarray,
    pursuer_pos: np.ndarray,
    pursuer_vel: np.ndarray,
    max_speed: float,
    max_force: float,
    look_ahead_gain: float,
    panic_radius: float,
) -> np.ndarray:
    to_pursuer = pursuer_pos - evader_pos
    dist = np.linalg.norm(to_pursuer)
    if dist > panic_radius:
        return np.zeros(2)
    t = look_ahead_gain * dist / (max_speed + 1e-9)
    future_pursuer = pursuer_pos + pursuer_vel * t
    return flee(evader_pos, evader_vel, future_pursuer, max_speed, max_force, panic_radius)


def wander(
    pos: np.ndarray,
    vel: np.ndarray,
    wander_angle: float,
    max_speed: float,
    max_force: float,
    circle_distance: float,
    circle_radius: float,
    angle_change: float,
    random_delta: float,
) -> tuple[np.ndarray, float, np.ndarray]:
    speed = np.linalg.norm(vel)
    if speed > 0:
        forward = vel / speed
    else:
        forward = np.array([1.0, 0.0])

    wander_angle += np.clip(random_delta, -1.0, 1.0) * angle_change
    circle_center = pos + forward * circle_distance
    displacement = np.array([np.cos(wander_angle), np.sin(wander_angle)]) * circle_radius
    target = circle_center + displacement
    return seek(pos, vel, target, max_speed, max_force), wander_angle, target


def containment(
    pos: np.ndarray,
    vel: np.ndarray,
    bounds: tuple[float, float, float, float],
    max_speed: float,
    max_force: float,
    look_ahead_time: float,
    margin: float,
) -> np.ndarray:
    min_x, min_y, max_x, max_y = bounds
    future_pos = pos + vel * look_ahead_time

    inside_x = min_x + margin <= future_pos[0] <= max_x - margin
    inside_y = min_y + margin <= future_pos[1] <= max_y - margin
    if inside_x and inside_y:
        return np.zeros(2)

    target = np.array(
        [
            np.clip(future_pos[0], min_x + margin, max_x - margin),
            np.clip(future_pos[1], min_y + margin, max_y - margin),
        ],
        dtype=float,
    )
    center = np.array([(min_x + max_x) * 0.5, (min_y + max_y) * 0.5])
    if np.allclose(target, future_pos):
        target = center
    else:
        target = target + limit_vec(center - target, margin)
    return seek(pos, vel, target, max_speed, max_force)


def step(pos: np.ndarray, vel: np.ndarray, force: np.ndarray, dt: float, max_speed: float):
    vel = vel + force * dt
    vel = limit_vec(vel, max_speed)
    pos = pos + vel * dt
    return pos, vel


def simulation_suchen_fliehen(steps=240, dt=0.1):
    sheep_pos = np.array([20.0, 20.0])
    sheep_vel = np.array([0.0, 0.0])
    target = np.array([80.0, 80.0])

    threat_pos = np.array([60.0, 60.0])

    max_speed = 2.5
    max_force = 1.2
    panic_radius = 25.0

    sheep_hist = [sheep_pos.copy()]
    threat_hist = [threat_pos.copy()]

    for i in range(steps):
        # Die Bedrohung bewegt sich langsam diagonal.
        threat_pos = threat_pos + np.array([-0.08, -0.04])

        f_seek = seek(sheep_pos, sheep_vel, target, max_speed, max_force)
        f_flee = flee(sheep_pos, sheep_vel, threat_pos, max_speed, max_force, panic_radius)
        force = f_seek + 1.6 * f_flee

        sheep_pos, sheep_vel = step(sheep_pos, sheep_vel, force, dt, max_speed)

        sheep_hist.append(sheep_pos.copy())
        threat_hist.append(threat_pos.copy())

    return np.array(sheep_hist), np.array(threat_hist), target


def simulation_verfolgen_ausweichen(steps=320, dt=0.1):
    pursuer_pos = np.array([10.0, 10.0])
    pursuer_vel = np.array([0.0, 0.0])

    evader_pos = np.array([70.0, 50.0])
    evader_vel = np.array([0.0, 0.0])

    p_speed, p_force = 2.7, 1.1
    e_speed, e_force = 2.9, 1.2
    look_ahead_gain = 0.9
    panic_radius = 35.0
    bounds = (0.0, 0.0, 100.0, 100.0)
    containment_margin = 10.0
    containment_look_ahead = 1.0
    wander_angle = 0.0

    pursuer_hist = [pursuer_pos.copy()]
    evader_hist = [evader_pos.copy()]

    for i in range(steps):
        f_evade = evade(
            evader_pos,
            evader_vel,
            pursuer_pos,
            pursuer_vel,
            e_speed,
            e_force,
            look_ahead_gain,
            panic_radius,
        )
        f_wander, wander_angle, _ = wander(
            evader_pos,
            evader_vel,
            wander_angle,
            e_speed,
            e_force,
            circle_distance=8.0,
            circle_radius=5.0,
            angle_change=0.25,
            random_delta=np.sin(i * 0.37),
        )
        f_contain_evader = containment(
            evader_pos,
            evader_vel,
            bounds,
            e_speed,
            e_force,
            containment_look_ahead,
            containment_margin,
        )
        evader_force = 1.4 * f_evade + 0.45 * f_wander + 1.1 * f_contain_evader

        pursuer_force = pursue(
            pursuer_pos,
            pursuer_vel,
            evader_pos,
            evader_vel,
            p_speed,
            p_force,
            look_ahead_gain,
        )
        pursuer_force = pursuer_force + 1.1 * containment(
            pursuer_pos,
            pursuer_vel,
            bounds,
            p_speed,
            p_force,
            containment_look_ahead,
            containment_margin,
        )

        evader_pos, evader_vel = step(evader_pos, evader_vel, limit_vec(evader_force, e_force), dt, e_speed)
        pursuer_pos, pursuer_vel = step(pursuer_pos, pursuer_vel, limit_vec(pursuer_force, p_force), dt, p_speed)
        evader_pos = np.clip(evader_pos, [bounds[0], bounds[1]], [bounds[2], bounds[3]])
        pursuer_pos = np.clip(pursuer_pos, [bounds[0], bounds[1]], [bounds[2], bounds[3]])

        pursuer_hist.append(pursuer_pos.copy())
        evader_hist.append(evader_pos.copy())

    return np.array(pursuer_hist), np.array(evader_hist)
