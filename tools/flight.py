"""The rocket's flight, step for step as scripts/hero.decay flies it.

The level generator uses it to prove every level can be finished and to find
the aim the tests replay. Change a constant here and in hero.decay together.
"""

import math

STEP = 1.0 / 60.0          # fixed flight step, seconds
G = 12.0                   # surface pull of a planet of mass r*r, units/s^2
SHIP_RADIUS = 0.35
WALL = 0.35                # how thick a hollow planet's shell is
LAUNCH_HEIGHT = 0.9        # how far above the pad the rocket starts
MAX_FLIGHT = 12.0          # seconds before a rocket is given up as lost
AIM_RATE = 45.0            # degrees a second while A or D is held
AIM_LIMIT = 75.0           # degrees either side of straight up
POWER_RATE = 3.0           # power a second while Q or E is held
STAR_REACH = 0.75
BOUNDS_MARGIN = 7.0


def body_pos(body, t):
    if body.get("orbit"):
        ox, oy, radius, speed, phase = body["orbit"]
        a = phase + speed * t
        return ox + math.cos(a) * radius, oy + math.sin(a) * radius
    return body["x"], body["y"]


def surface_angle(body, degrees, t):
    """Radians round `body` of a point that stood at `degrees` when the level began.

    A spinning planet carries its launchers, switches and Pip round with it.
    """
    return math.radians(degrees) + body.get("spin", 0.0) * t


def inside_shell(body, x, y, t):
    """Whether (x, y) is inside a hollow planet's shell, where it has no pull."""
    if not body.get("hollow"):
        return False
    bx, by = body_pos(body, t)
    return math.hypot(x - bx, y - by) < body["r"] - WALL


def in_door(body, x, y, t):
    """Whether (x, y) lines up with the gap in a hollow planet's shell."""
    bx, by = body_pos(body, t)
    centre = math.radians(body.get("door", 0.0)) + body.get("spin", 0.0) * t
    a = math.atan2(y - by, x - bx) - centre
    a = (a + math.pi) % (2 * math.pi) - math.pi
    return abs(a) < math.radians(body.get("door_width", 50.0)) / 2


def mass(body):
    return body["r"] ** 2 * body.get("density", 1.0)


def launch_state(body, degrees, aim, power, t):
    """Where a rocket starts, and how fast, from a pad at `degrees` on `body`."""
    cx, cy = body_pos(body, t)
    up = surface_angle(body, degrees, t)
    r = body["r"] + LAUNCH_HEIGHT
    x, y = cx + math.cos(up) * r, cy + math.sin(up) * r
    # A positive aim turns clockwise from the pad's up, as D does.
    d = up - math.radians(aim)
    return x, y, math.cos(d) * power, math.sin(d) * power


def rock_pos(rock, t):
    ox, oy, radius, speed, phase = rock["orbit"]
    a = phase + speed * t
    return ox + math.cos(a) * radius, oy + math.sin(a) * radius


def fly(bodies, start, stars, bounds, t0, source, rocks=(), off=frozenset()):
    """Flies from `start` until it lands, burns, is smashed or is lost.

    Bodies whose index is in `off` have had their pull switched off; they are
    still solid. Returns (outcome, body or rock index or None, stars taken,
    path, seconds). outcome is "land", "sun", "home"
    (back on its own planet), "rock", "wall" (the inside of a hollow planet's
    shell) or "lost".
    """
    x, y, vx, vy = start
    t = t0
    taken = set()
    path = [(x, y)]
    min_x, min_y, max_x, max_y = bounds
    for n in range(int(MAX_FLIGHT / STEP)):
        ax = ay = 0.0
        for k, b in enumerate(bodies):
            if k in off or inside_shell(b, x, y, t):
                continue
            bx, by = body_pos(b, t)
            dx, dy = bx - x, by - y
            d2 = dx * dx + dy * dy
            d = math.sqrt(d2)
            f = G * mass(b) / (d2 * d)
            ax += dx * f
            ay += dy * f
        vx += ax * STEP
        vy += ay * STEP
        x += vx * STEP
        y += vy * STEP
        t += STEP
        path.append((x, y))
        for i, (sx, sy) in enumerate(stars):
            if math.hypot(sx - x, sy - y) < STAR_REACH:
                taken.add(i)
        for i, rock in enumerate(rocks):
            rx, ry = rock_pos(rock, t)
            if math.hypot(rx - x, ry - y) < rock["size"] + SHIP_RADIUS:
                return "rock", i, taken, path, t - t0
        for i, b in enumerate(bodies):
            bx, by = body_pos(b, t)
            d = math.hypot(bx - x, by - y)
            if b.get("hollow"):
                if b["r"] - WALL - SHIP_RADIUS < d < b["r"] + SHIP_RADIUS and not in_door(b, x, y, t):
                    if d < b["r"]:
                        return "wall", i, taken, path, t - t0
                    if i == source:
                        return "home", i, taken, path, t - t0
                    return "land", i, taken, path, t - t0
                continue
            if d < b["r"] + SHIP_RADIUS:
                if b.get("sun"):
                    return "sun", i, taken, path, t - t0
                if i == source:
                    return "home", i, taken, path, t - t0
                return "land", i, taken, path, t - t0
        if x < min_x - BOUNDS_MARGIN or x > max_x + BOUNDS_MARGIN \
                or y < min_y - BOUNDS_MARGIN or y > max_y + BOUNDS_MARGIN:
            return "lost", None, taken, path, t - t0
    return "lost", None, taken, path, MAX_FLIGHT


def power_after(launcher, frames):
    """A launcher's power after E is held for so many frames (Q is negative)."""
    if launcher.get("max_power", 0.0) <= launcher.get("min_power", 0.0):
        return launcher["power"]
    p = launcher["power"]
    step = POWER_RATE * STEP if frames > 0 else -POWER_RATE * STEP
    for _ in range(abs(frames)):
        # Clamped each frame, as the game does.
        p = max(launcher["min_power"], min(launcher["max_power"], p + step))
    return p


def aim_after(frames, launcher=None):
    """The aim, in degrees, after D is held for so many frames (A is negative)."""
    if launcher is not None and not launcher.get("turns", True):
        return 0.0
    return max(-AIM_LIMIT, min(AIM_LIMIT, frames * AIM_RATE * STEP))
