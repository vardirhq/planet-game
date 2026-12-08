"""The rocket's flight, step for step as scripts/hero.decay flies it.

The level generator uses it to prove every level can be finished and to find
the aim the tests replay. Change a constant here and in hero.decay together.
"""

import math

STEP = 1.0 / 60.0          # fixed flight step, seconds
G = 12.0                   # surface pull of a planet of mass r*r, units/s^2
SHIP_RADIUS = 0.35
WALL = 0.35                # how thick a hollow planet's shell is
CLOCK_BONUS = 5.0
SHARK_SPEED = 3.0          # how fast a space shark swims after a rocket
SHARK_REACH = 0.8          # and how near it has to get to eat it
LAUNCH_HEIGHT = 0.9        # how far above the pad the rocket starts
MAX_FLIGHT = 12.0          # seconds before a rocket is given up as lost
AIM_RATE = 45.0            # degrees a second while A or D is held
AIM_LIMIT = 75.0           # degrees either side of straight up
POWER_RATE = 3.0           # power a second while Q or E is held
STAR_REACH = 0.75
BOUNDS_MARGIN = 7.0
PORTAL_RADIUS = 0.8        # a rocket this near a wormhole's end goes in
SPOT_HALF = 14.0           # degrees either side of a boss's sore spot that hit it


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
    return math.radians(degrees + body.get("turned", 0.0)) + body.get("spin", 0.0) * t


def inside_shell(body, x, y, t):
    """Whether (x, y) is inside a hollow planet's shell, where it has no pull."""
    if not body.get("hollow"):
        return False
    bx, by = body_pos(body, t)
    return math.hypot(x - bx, y - by) < body["r"] - WALL


def in_door(body, x, y, t):
    """Whether (x, y) lines up with the gap in a hollow planet's shell."""
    if body.get("shut"):
        return False    # a boss keeps its mouth shut until it is beaten
    bx, by = body_pos(body, t)
    centre = surface_angle(body, body.get("door", 0.0), t)
    a = math.atan2(y - by, x - bx) - centre
    a = (a + math.pi) % (2 * math.pi) - math.pi
    return abs(a) < math.radians(body.get("door_width", 50.0)) / 2


def spot_hit(body, x, y, t):
    """The sore spot on a boss that a rocket landing at (x, y) hits, or None.

    `spots` are degrees round the boss as the level begins; `hit` those
    already hit, by index.
    """
    bx, by = body_pos(body, t)
    for i, deg in enumerate(body.get("spots", [])):
        if i in body.get("hit", ()):
            continue
        a = math.atan2(y - by, x - bx) - surface_angle(body, deg, t)
        if abs((a + math.pi) % (2 * math.pi) - math.pi) < math.radians(SPOT_HALF):
            return i
    return None


def through_portal(x, y, portals, skip):
    """A wormhole's work for one step: (x, y, skip) after it.

    `portals` is a flat list of ends, paired 0-1, 2-3 and so on. A rocket that
    goes into one end comes out of the other at the same offset and the same
    speed; `skip` is the end it came out of, ignored until the rocket is clear
    of it, or -1.
    """
    if skip >= 0:
        sx, sy = portals[skip]
        if math.hypot(x - sx, y - sy) >= PORTAL_RADIUS:
            skip = -1
    for i, (px, py) in enumerate(portals):
        if i != skip and math.hypot(x - px, y - py) < PORTAL_RADIUS:
            ex, ey = portals[i ^ 1]
            return ex + (x - px), ey + (y - py), i ^ 1
    return x, y, skip


def bounce(body, x, y, vx, vy, t):
    """A bouncy planet throws back a rocket that touches it, as fast as it came."""
    bx, by = body_pos(body, t)
    d = math.hypot(x - bx, y - by)
    reach = body["r"] + SHIP_RADIUS
    if d >= reach or d == 0:
        return x, y, vx, vy
    if body.get("hollow") and (d < body["r"] - WALL or in_door(body, x, y, t)):
        return x, y, vx, vy     # inside a bouncy shell, or through its door
    if spot_hit(body, x, y, t) is not None:
        return x, y, vx, vy     # a bouncy boss's sore spot is soft
    nx, ny = (x - bx) / d, (y - by) / d
    vn = vx * nx + vy * ny
    if vn < 0:
        vx, vy = vx - 2 * vn * nx, vy - 2 * vn * ny
    # Just clear of the surface, so rounding never counts it as touching.
    return bx + nx * (reach + 1e-6), by + ny * (reach + 1e-6), vx, vy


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


class Flight(tuple):
    """What fly() returns, (outcome, index, stars taken, path, seconds), and
    where the level's shark got to (`shark`)."""
    shark = None


def swim(shark, x, y):
    """One step of a shark swimming at a rocket at (x, y), as the game's swim()."""
    sx, sy = shark
    dx, dy = x - sx, y - sy
    n = math.hypot(dx, dy)
    if n < 0.0001:
        return shark
    k = min(n, SHARK_SPEED * STEP) / n
    return sx + dx * k, sy + dy * k


def fly(bodies, start, stars, bounds, t0, source, rocks=(), off=frozenset(), shark=None):
    out = _fly(bodies, start, stars, bounds, t0, source, rocks, off, shark)
    result = Flight(out[:5])
    result.shark = out[5]
    return result


def _fly(bodies, start, stars, bounds, t0, source, rocks, off, shark):
    """Flies from `start` until it lands, burns, is smashed or is lost.

    Bodies whose index is in `off` have had their pull switched off; they are
    still solid. Returns (outcome, body or rock index or None, stars taken,
    path, seconds). outcome is "land", "sun" (a sun or black hole), "home"
    (back on its own planet), "rock", "eaten" (by the shark), "wall" (the
    inside of a hollow planet's shell), "hit" (a boss's sore spot) or "lost".
    """
    x, y, vx, vy = start
    portals = getattr(rocks, "portals", ())
    winds = getattr(rocks, "winds", ())
    skip = -1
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
        for wx, wy, wr, wax, way in winds:
            if math.hypot(x - wx, y - wy) < wr:
                ax += wax
                ay += way
        vx += ax * STEP
        vy += ay * STEP
        x += vx * STEP
        y += vy * STEP
        x, y, skip = through_portal(x, y, portals, skip)
        for b in bodies:
            if b.get("bouncy"):
                x, y, vx, vy = bounce(b, x, y, vx, vy, t + STEP)
        t += STEP
        path.append((x, y))
        for i, (sx, sy) in enumerate(stars):
            if math.hypot(sx - x, sy - y) < STAR_REACH:
                taken.add(i)
        if shark is not None:
            shark = swim(shark, x, y)
        for i, rock in enumerate(rocks):
            rx, ry = rock_pos(rock, t)
            if math.hypot(rx - x, ry - y) < rock["size"] + SHIP_RADIUS:
                return "rock", i, taken, path, t - t0, shark
        if shark is not None and math.hypot(shark[0] - x, shark[1] - y) < SHARK_REACH:
            return "eaten", None, taken, path, t - t0, shark
        for i, b in enumerate(bodies):
            if b.get("bouncy") and not b.get("spots"):
                continue
            bx, by = body_pos(b, t)
            d = math.hypot(bx - x, by - y)
            if b.get("hollow"):
                if b["r"] - WALL - SHIP_RADIUS < d < b["r"] + SHIP_RADIUS and not in_door(b, x, y, t):
                    if d < b["r"]:
                        return "wall", i, taken, path, t - t0, shark
                    if i == source:
                        return "home", i, taken, path, t - t0, shark
                    if spot_hit(b, x, y, t) is not None:
                        return "hit", i, taken, path, t - t0, shark
                    return "land", i, taken, path, t - t0, shark
                continue
            if d < b["r"] + SHIP_RADIUS:
                if b.get("sun") or b.get("hole"):
                    return "sun", i, taken, path, t - t0, shark
                if i == source:
                    return "home", i, taken, path, t - t0, shark
                return "land", i, taken, path, t - t0, shark
        if x < min_x - BOUNDS_MARGIN or x > max_x + BOUNDS_MARGIN \
                or y < min_y - BOUNDS_MARGIN or y > max_y + BOUNDS_MARGIN:
            return "lost", None, taken, path, t - t0, shark
    return "lost", None, taken, path, MAX_FLIGHT, shark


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
