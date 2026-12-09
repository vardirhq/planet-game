#!/usr/bin/env python3
"""Writes the scenes: title.scene and one level-N.scene per level in levels.py.

Edit tools/levels.py (or the look here) and run `python3 tools/level.py`
rather than editing a scene by hand. Before writing anything it flies each
level's solution through tools/flight.py and refuses a level that cannot be
finished, or whose solution sits on a knife edge. It also writes
tests/solutions.sh, the steps that replay each solution in the real game.
"""

import json
import math
import random
from pathlib import Path

import flight
from levels import BLUE, GREEN, GREY, HOME, ICE, LEVELS, ORANGE, PURPLE, TEAL, WORLD_LEVELS, WORLDS, rocks
from looks import paint
from scene import Scene, colour, particles, script, shape, text, transform, ui_shape

ROOT = Path(__file__).resolve().parent.parent
HALF_HEIGHT = 0.45
DOTS = 120
# The solution's aim must sit this many frames inside its window, each side,
# and launching this many frames early or late must still get there.
MARGIN = 3
# A space star must still be in reach when the aim is this many frames off the
# solution's, so a press a frame early or late does not cost it.
STAR_SLACK = 2


def environment(s, space=(0.05, 0.04, 0.12)):
    s.add("environment", "Environment", env={"sindri.environment": {
        "background": colour(space),
        "shadows": {"enabled": False, "map_size": 1024, "distance": 32.0, "bias": 0.002},
    }})


def sky(s, rng, x0, y0, x1, y1, count, theme=None):
    """The far sky: stars, a few soft nebulae, distant galaxies and a passing comet,
    in the colours of the level's world."""
    theme = theme or WORLD_LEVELS[0][3]
    for i in range(3):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        hue = rng.choice(theme["nebulae"])
        # Many faint layers, largest first, so its edge fades rather than stops.
        for j in range(7):
            k = rng.uniform(4, 10) * (1 - j * 0.09)
            s.add(f"nebula-{i}-{j}", "Nebula",
                  transform(x + rng.uniform(-2.5, 2.5), y + rng.uniform(-1.5, 1.5), -1.2, k,
                            k * rng.uniform(0.45, 0.75), rng.uniform(0, 3)),
                  look=shape("ellipse", (*hue, 0.016), layer=0, blend="add"))
    for i in range(2):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        tilt = rng.uniform(0, 3)
        gid = s.add(f"galaxy-{i}", "Galaxy", transform(x, y, -1.1, 1, 1, tilt))
        for j, (w, h, a) in enumerate([(3.2, 1.0, 0.07), (2.0, 0.6, 0.12), (0.6, 0.35, 0.5)]):
            s.add(f"galaxy-{i}-{j}", "Galaxy Glow", transform(0, 0, 0, w, h), parent=gid,
                  look=shape("ellipse", (*theme["galaxies"], a), layer=0, blend="add"))
    for i in range(count):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        size = rng.choice([0.06, 0.08, 0.1, 0.14])
        glow = rng.uniform(0.45, 1.0)
        s.add(f"sky-{i}", "Sky Star", transform(x, y, -1.0, size, size),
              look=shape("ellipse", (glow, glow, min(1.0, glow + 0.1)), layer=0))
    # A comet drifts across now and then, its tail streaming behind it.
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    comet = s.add("comet", "Comet", transform(x0, rng.uniform(y0, y1), -0.9, 0.35, 0.35),
                  look=shape("ellipse", (0.85, 0.95, 1.0), layer=0),
                  drift=script("scripts/world.decay", "Comet", speed=round(rng.uniform(1.2, 2.0), 2),
                               centre_x=round(cx, 2), centre_y=round(cy, 2),
                               span=round(max(x1 - x0, y1 - y0) * 0.6, 2),
                               heading=round(rng.uniform(-0.4, 0.4), 3)),
                  tail=particles(rate=40.0, lifetime=1.6, speed=0.1, spread=360, size=0.3,
                                 size_end=0.02, colors=((0.7, 0.9, 1.0, 0.6), (0.4, 0.5, 1.0, 0.0)),
                                 layer=0, glow=True))


def star_points():
    pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        d = 0.5 if k % 2 == 0 else 0.22
        pts.append([round(math.cos(a) * d, 4), round(math.sin(a) * d, 4)])
    return pts


def star(s, id, x, y):
    s.add(f"{id}-sparkle", "Star Sparkle", transform(x, y, 0.0),
          sparkle=particles("textures/spark.png", rate=2.5, max_alive=6, lifetime=0.8,
                            speed=0.3, spread=360, size=0.35, size_end=0.05,
                            colors=((1.0, 0.95, 0.6, 1.0), (1.0, 0.85, 0.3, 0.0)),
                            shape_kind="circle", shape_size=(0.7, 0.7), layer=6, glow=True))
    s.add(id, "Star", transform(x, y, 0.0, 0.62, 0.62), tags=["star"],
          look=shape("polygon", (1.0, 0.86, 0.25), (1.0, 0.98, 0.75), 0.08,
                     layer=6, points=star_points()),
          spin=script("scripts/world.decay", "Spinner"))


WORMHOLE_COLOURS = [(0.35, 0.9, 1.0), (1.0, 0.45, 0.9), (0.6, 1.0, 0.4)]


def wormhole(s, i, pair):
    """Both ends of a wormhole, swirling in the same colour so they read as a pair."""
    rgb = WORMHOLE_COLOURS[i % len(WORMHOLE_COLOURS)]
    for j, (x, y) in enumerate(pair):
        id = f"wormhole-{i}-{j}"
        s.add(id, f"Wormhole {i} {'AB'[j]}", transform(x, y, 0.0), tags=["portal"],
              brain=script("scripts/world.decay", "Portal",
                           other_name=f"Wormhole {i} {'AB'[1 - j]}"))
        size = 2 * flight.PORTAL_RADIUS + 0.4
        s.add(f"{id}-glow", "Wormhole Glow", transform(0, 0, 0, size * 1.6, size * 1.6), parent=id,
              look=shape("ellipse", (*rgb, 0.12), layer=5, blend="add"))
        for k in range(3):
            # Rings turning opposite ways, each squashed a little, so it swirls.
            sk = size * (1.0 - k * 0.25)
            s.add(f"{id}-ring-{k}", "Wormhole Ring", transform(0, 0, 0, sk, sk * 0.85, k), parent=id,
                  look=shape("ellipse", (0, 0, 0, 0), (*rgb, 0.85 - k * 0.15), 0.08 / sk, layer=6),
                  spin=script("scripts/world.decay", "Swirl", speed=(2.5 + k) * (-1) ** k))
        s.add(f"{id}-core", "Wormhole Core", transform(0, 0, 0, size * 0.3, size * 0.3), parent=id,
              look=shape("ellipse", (0.02, 0.0, 0.06), (*rgb, 1.0), 0.1, layer=6))


def wind(s, i, w, rng):
    """A patch of solar wind: a pale disc with streaks blowing across it."""
    x, y, r, ax, ay = w
    id = f"wind-{i}"
    s.add(id, f"Wind {i}", transform(x, y, 0.0), tags=["wind"],
          brain=script("scripts/world.decay", "Wind", radius=float(r), ax=float(ax), ay=float(ay)))
    s.add(f"{id}-disc", "Wind Disc", transform(0, 0, 0, 2 * r, 2 * r), parent=id,
          look=shape("ellipse", (0.75, 0.9, 1.0, 0.06), (0.75, 0.9, 1.0, 0.25), 0.02 / r * 2,
                     layer=1))
    turn = math.atan2(ay, ax)
    for k in range(int(r * 3)):
        side = (k + 0.5) / int(r * 3) * 2 - 1      # across the patch, -1 to 1
        chord = 2 * r * math.sqrt(1 - side * side)
        s.add(f"{id}-streak-{k}", "Wind Streak", transform(0, 0, 0, 0.6, 0.06, turn), parent=id,
              look=shape("rect", (0.85, 0.95, 1.0, 0.5), layer=2, corner_radius=0.5),
              brain=script("scripts/world.decay", "Streak", side=side * r, chord=chord,
                           start_at=float(rng.uniform(0, 1)), speed=float(math.hypot(ax, ay)) * 0.6,
                           turn=turn))


def clock(s, id, x, y):
    """A pocket clock floating in space: worth extra seconds on a rush level."""
    c = s.add(id, "Clock", transform(x, y, 0.0, 0.9, 0.9), tags=["clock"],
              look=shape("ellipse", (1.0, 0.97, 0.88), (0.95, 0.55, 0.2), 0.14, layer=6))
    s.add(f"{id}-bell", "Clock Bell", transform(0, 0.55, 0, 0.3, 0.18), parent=id,
          look=shape("ellipse", (0.95, 0.55, 0.2), layer=5))
    for k, (h, w, turn) in enumerate([(0.32, 0.07, 0.0), (0.22, 0.08, 2.1)]):
        # Each hand turns on a pivot at the clock's middle.
        s.add(f"{id}-pivot-{k}", "Clock Pivot", transform(0, 0, 0, 1.0, 1.0, turn), parent=id,
              spin=script("scripts/world.decay", "Spinner", speed=-(4.0 - 3.5 * k)))
        s.add(f"{id}-hand-{k}", "Clock Hand", transform(0, h / 2, 0, w, h), parent=f"{id}-pivot-{k}",
              look=shape("rect", (0.2, 0.15, 0.3), layer=7))
    return c


def planet(s, rng, pid, name, b, tags, body_script, parent=None):
    """A planet, with its air, spots and grass as children so a moon carries them."""
    x, y = flight.body_pos(b, 0.0)
    r, fill, stroke = b["r"], b["fill"], b["stroke"]
    parts = {"look": shape("ellipse", fill, stroke, 0.05, layer=2)}
    if b.get("hollow"):
        # Dim inside, so what is in there shows.
        parts["look"] = shape("ellipse", (0.0, 0.0, 0.0, 0.35), (0, 0, 0, 0), 0.0, layer=1)
    if body_script:
        parts["body"] = body_script
    s.add(pid, name, transform(x, y, 0.0, 2 * r, 2 * r), parent=parent, tags=tags, **parts)
    if b.get("hollow"):
        shell(s, pid, b)
    else:
        paint(s, rng, pid, name, b)


def shell(s, pid, b):
    """A hollow planet's wall, in pieces round its edge, with the door left open."""
    r, wall = b["r"], flight.WALL
    count = max(24, int(2 * math.pi * r / 0.3))
    mid = 0.5 - wall / (4 * r)      # the wall's middle, in the planet's own unit circle
    if b.get("spots"):
        s.add(f"{pid}-mouth", f"{b['name']} Mouth", transform(0, 0, 0), parent=pid)
    for j in range(count):
        a = 2 * math.pi * j / count
        piece = transform(math.cos(a) * mid, math.sin(a) * mid, 0, wall / (2 * r) + 0.01,
                          2 * math.pi * mid / count * 1.2, a)
        if flight.in_door(dict(b, x=0, y=0, spin=0.0, shut=False), math.cos(a) * r,
                          math.sin(a) * r, 0.0):
            if b.get("spots"):
                # A boss's door is its mouth: lips pressed shut until it is beaten.
                s.add(f"{pid}-lip-{j}", "Lip", piece, parent=f"{pid}-mouth",
                      look=shape("rect", (0.75, 0.2, 0.3), (0.4, 0.05, 0.12), 0.02, layer=2))
            continue
        s.add(f"{pid}-wall-{j}", "Shell", piece,
              parent=pid, look=shape("rect", b["fill"], b["stroke"], 0.02, layer=2))


def boss_face(s, pid, name, b):
    """A boss's eyes, teeth either side of its mouth, and its sore spots."""
    r = b["r"]
    door = math.radians(b["door"])
    half = math.radians(b.get("door_width", 50.0)) / 2
    for side in (-1, 1):
        # Eyes a little in from the rim, either side of the mouth's far side.
        a = door + math.pi + side * 0.5
        ex, ey = math.cos(a) * 0.36, math.sin(a) * 0.36
        eye = f"{pid}-eye-{side + 1}"
        s.add(eye, "Boss Eye", transform(ex, ey, 0, 0.16, 0.16), parent=pid,
              look=shape("ellipse", (1.0, 1.0, 0.95), (0.2, 0.05, 0.1), 0.06, layer=3))
        s.add(f"{eye}-pupil", "Boss Pupil", transform(0, 0, 0, 0.45, 0.45), parent=eye,
              look=shape("ellipse", (0.1, 0.05, 0.1), layer=4),
              brain=script("scripts/world.decay", "Eye", boss_name=name))
        # An angry brow over each eye.
        s.add(f"{eye}-brow", "Boss Brow", transform(ex * 1.3, ey * 1.3, 0, 0.035, 0.1,
                                                       a - side * 0.4),
              parent=pid, look=shape("rect", (0.25, 0.05, 0.12), layer=4))
        for k in range(3):
            # Teeth just outside the mouth's corners, pointing in.
            t = door + side * (half + 0.05 + k * 0.09)
            s.add(f"{pid}-tooth-{side + 1}-{k}", "Boss Tooth",
                  transform(math.cos(t) * 0.47, math.sin(t) * 0.47, 0, 0.05, 0.06, t + math.pi / 2),
                  parent=pid, look=shape("polygon", (1.0, 1.0, 0.95), (0.4, 0.4, 0.4), 0.04,
                                         layer=4, count=3.0))
    for i, deg in enumerate(b["spots"]):
        a = math.radians(deg)
        k = 1.1 / (2 * r)
        s.add(f"{pid}-spot-{i}", "Sore Spot", transform(math.cos(a) * 0.5, math.sin(a) * 0.5, 0.1,
                                                        k, k * 0.8, a - math.pi / 2),
              parent=pid, tags=["spot"],
              look=shape("ellipse", (1.0, 0.35, 0.45), (1.0, 0.85, 0.3), 0.12, layer=5),
              brain=script("scripts/world.decay", "Spot", deg=float(deg), boss_name=name))


def on_surface(b, degrees, height, t=0.0):
    x, y = flight.body_pos(b, t)
    a = flight.surface_angle(b, degrees, t)
    return (x + math.cos(a) * (b["r"] + height), y + math.sin(a) * (b["r"] + height)), a - math.pi / 2


def bounds(level):
    xs, ys = [], []
    for b in level["bodies"]:
        if b.get("orbit"):
            ox, oy, rad, *_ = b["orbit"]
            xs += [ox - rad - b["r"], ox + rad + b["r"]]
            ys += [oy - rad - b["r"], oy + rad + b["r"]]
        else:
            for x, y in [(b["x"], b["y"])] + ([b["slide"]] if b.get("slide") else []):
                xs += [x - b["r"], x + b["r"]]
                ys += [y - b["r"], y + b["r"]]
    for pair in level.get("wormholes", []):
        for x, y in pair:
            xs += [x - 1.0, x + 1.0]
            ys += [y - 1.0, y + 1.0]
    for b in level.get("belts", []):
        reach = b["radius"] + b["size"]
        xs += [b["x"] - reach, b["x"] + reach]
        ys += [b["y"] - reach, b["y"] + reach]
    return min(xs), min(ys), max(xs), max(ys)


def launches(level):
    """The solution's launches as (launcher index, aim frames, power frames).

    There is no time to give: the world only moves while a rocket flies, so
    each launch goes at the clock the flights before it left."""
    return [tuple(s) + (0,) * (3 - len(s)) for s in level["solution"]]


def thrown(level, k):
    """The switches, levers and buttons thrown before launch `k`: those Pip
    flips, and the buttons on worlds that earlier ring shots landed on."""
    out = [sw for sw, before in level.get("flips", []) if before <= k]
    for j, world in level.get("rings", {}).items():
        if j < k:
            out += [i for i, sw in enumerate(level["switches"])
                    if sw.get("button") and sw["body"] == world]
    return out


def comes_back(level, k):
    """Whether launch `k` is fired at a button world or a boss's sore spot,
    and so comes back to its pad."""
    return k in level.get("rings", {}) or k in level.get("hits", {})


def at_launch(level, k):
    """The level as it stands when launch `k` goes: the levers flipped by then
    have slid their planets to the other ends of their tracks, and a boss has
    turned once for each sore spot hit, opening its mouth after the last."""
    hit = {level["hits"][j] for j in level.get("hits", {}) if j < k}
    if hit:
        level = dict(level, bodies=[dict(b) for b in level["bodies"]])
        for i, b in enumerate(level["bodies"]):
            if b.get("spots") and b.get("slide") and len(hit) % 2:
                # A boss on a track flinches to its other end at each hit,
                # and whatever rides inside goes with it.
                b["x"], b["y"], b["slide"] = b["slide"][0], b["slide"][1], (b["x"], b["y"])
                if b.get("rider") is not None:
                    r = level["bodies"][b["rider"]]
                    r["x"], r["y"], r["slide"] = r["slide"][0], r["slide"][1], (r["x"], r["y"])
            if b.get("spots"):
                b["hit"] = hit
                b["turned"] = b.get("turn", 0.0) * len(hit)
                b["shut"] = len(hit) < len(b["spots"])
    moved = set()
    # A recoiling planet is kicked along its track by each launch from it
    # that lands somewhere new.
    for j, (li, *_) in enumerate(launches(level)[:max(k, 0)]):
        source = level["launchers"][li]["body"]
        if level["bodies"][source].get("recoil") and not comes_back(level, j):
            moved ^= {source}
    for sw in thrown(level, k):
        if level["switches"][sw].get("moves"):
            moved ^= {level["switches"][sw]["target"]}
            if "also" in level["switches"][sw]:
                moved ^= {level["switches"][sw]["also"]}
    if not moved:
        return level
    bodies = [dict(b) for b in level["bodies"]]
    for i in moved:
        bodies[i]["x"], bodies[i]["y"] = bodies[i]["slide"]
    return dict(level, bodies=bodies)


def switched_off(level, k):
    """The bodies whose pull is off when launch `k` of the solution goes."""
    off = {i for i, b in enumerate(level["bodies"]) if b.get("off")}
    for sw in thrown(level, k):
        if not level["switches"][sw].get("moves"):
            off ^= {level["switches"][sw]["target"]}
    return frozenset(off)


def adjustable(launcher):
    return launcher.get("max_power", 0.0) > launcher.get("min_power", 0.0)


def window(level, launcher, frames, t0, push=0, pull_off=frozenset()):
    """The run of aims either side of `frames` that end the same way it does."""
    bodies = level["bodies"]
    b = bodies[launcher["body"]]

    def outcome(f, t=t0, p=push):  # noqa: B008
        power = flight.power_after(launcher, p)
        start = flight.launch_state(b, launcher["deg"], flight.aim_after(f, launcher), power, t)
        got = flight.fly(bodies, start, [], bounds(level), t, launcher["body"],
                         rocks(level), pull_off, level.get("shark"))
        outcome.shark = got.shark
        o, i, _, path, secs = got
        return (o, i), path, secs

    want, path, secs = outcome(frames)
    shark = outcome.shark
    if adjustable(launcher):
        for off in range(-MARGIN, MARGIN + 1):
            got = outcome(frames, t0, push + off)[0]
            assert got == want, f"power {off} frames off ends {got}, not {want}"
    lo = frames
    while lo - 1 >= frames - 20 and outcome(lo - 1)[0] == want:
        lo -= 1
    hi = frames
    while hi + 1 <= frames + 20 and outcome(hi + 1)[0] == want:
        hi += 1
    return want, path, secs, lo, hi, shark


def every_shot(level, li, off=frozenset()):
    """Where every aim and power of launcher `li` ends, as a set of (outcome, body)."""
    l = level["launchers"][li]
    b = level["bodies"][l["body"]]
    limit = int(flight.AIM_LIMIT / (flight.AIM_RATE * flight.STEP)) + 1
    aims = range(-limit, limit + 1) if l.get("turns", True) else [0]
    pushes = [0]
    if adjustable(l):
        rate = flight.POWER_RATE * flight.STEP
        lo = -int((l["power"] - l["min_power"]) / rate) - 1
        hi = int((l["max_power"] - l["power"]) / rate) + 1
        pushes = list(range(lo, hi + 1, 2))
    ends = set()
    for p in pushes:
        for f in aims:
            start = flight.launch_state(b, l["deg"], flight.aim_after(f, l),
                                        flight.power_after(l, p), 0.0)
            o, i = flight.fly(level["bodies"], start, [], bounds(level), 0.0, l["body"],
                              rocks(level), off, level.get("shark"))[:2]
            ends.add((o, i))
    return ends


def solve(n, level):
    """Flies the solution; returns the space stars' positions and each flight."""
    bodies = level["bodies"]
    for l in level["launchers"]:
        assert not bodies[l["body"]].get("orbit"), "launchers stand on still planets"
    if level.get("needs_flips"):
        # A puzzle: as the level starts, no shot from anywhere gets home.
        for li in range(len(level["launchers"])):
            assert ("land", level["home"]) not in every_shot(level, li, switched_off(level, -1)), \
                f"level {n + 1}: launcher {li} reaches home without a switch or lever"
    if level.get("needs_wormhole"):
        # Home is only reached through the wormhole.
        closed = dict(level, wormholes=[])
        for li in range(len(level["launchers"])):
            assert ("land", level["home"]) not in every_shot(closed, li), \
                f"level {n + 1}: launcher {li} reaches home without the wormhole"
    if level.get("needs_wind"):
        # This destination is only reached with the wind's help.
        calm = dict(level, winds=[])
        target = level.get("wind_target", level["home"])
        for li in range(len(level["launchers"])):
            assert ("land", target) not in every_shot(calm, li), \
                f"level {n + 1}: launcher {li} reaches body {target} without the wind"
    if level.get("needs_bounce"):
        # Home is only reached by bouncing.
        flat = dict(level, bodies=[dict(b, bouncy=False) for b in bodies])
        for li in range(len(level["launchers"])):
            assert ("land", level["home"]) not in every_shot(flat, li), \
                f"level {n + 1}: launcher {li} reaches home without bouncing"
    flights = []
    plan = launches(level)
    # A launcher's rocket goes once, unless it comes back.
    spent = [li for k, (li, *_) in enumerate(plan) if not comes_back(level, k)]
    assert len(spent) == len(set(spent)), f"level {n + 1}: a launcher is used twice"
    clock = 0.0
    shark = level.get("shark")
    sharks = []  # where the shark is as each launch goes
    for k, (li, frames, push) in enumerate(plan):
        t0 = clock
        launcher = level["launchers"][li]
        last = k == len(plan) - 1
        target = level["home"] if last else level["launchers"][plan[k + 1][0]]["body"]
        ring = comes_back(level, k)
        if k in level.get("hits", {}):
            # Fired at a boss's sore spot: it hits, the boss turns, and the
            # rocket comes back.
            target = next(i for i, b in enumerate(bodies) if b.get("spots"))
        elif ring:
            # Fired at a button world: it presses the buttons and comes back.
            target = level["rings"][k]
            assert not any(l["body"] == target for l in level["launchers"]), \
                f"level {n + 1}: a ring shot lands where it could launch again"
        if push:
            assert adjustable(launcher), f"level {n + 1}: launcher {li} has a fixed power"
            p = flight.power_after(launcher, push)
            assert launcher["min_power"] < p < launcher["max_power"], \
                f"level {n + 1}: power {p} is at an end of its range"
        assert launcher.get("turns", True) or frames == 0, f"level {n + 1}: launcher {li} cannot turn"
        sharks.append(shark)
        now = dict(at_launch(level, k), shark=shark)
        want, path, secs, lo, hi, shark_end = window(now, launcher, frames, t0, push,
                                                     switched_off(level, k))
        name = f"level {n + 1} launch {k + 1}"
        if k in level.get("hits", {}):
            assert want == ("hit", target), f"{name} ends {want}, not on a sore spot"
            end = path[-1]
            spot = flight.spot_hit(now["bodies"][target], end[0], end[1], t0 + secs)
            assert spot == level["hits"][k], f"{name} hits sore spot {spot}, not {level['hits'][k]}"
        else:
            assert want == ("land", target), f"{name} ends {want}, not on body {target}"
        assert frames - lo >= MARGIN and hi - frames >= MARGIN, \
            f"{name}: aim {frames} is too near the edge of {lo}..{hi}"
        flights.append((path, secs, t0))
        if not ring:
            clock += secs  # a rocket that comes back rewinds the world
            shark = shark_end
    moving = level.get("belts") or level.get("shark") or any(
        b.get("spin") or b.get("orbit") for b in bodies)
    for k in range(len(plan) - 1):
        if not moving or comes_back(level, k):
            continue
        # The world turns while a rocket flies, so how long one flight takes
        # sets up the next. A slightly different aim must still leave the
        # next launch working.
        li, frames, push = plan[k]
        nli, nframes, npush = plan[k + 1]
        launcher, nxt = level["launchers"][li], level["launchers"][nli]
        target = level["home"] if k + 1 == len(plan) - 1 else level["launchers"][plan[k + 2][0]]["body"]
        if comes_back(level, k + 1):
            continue
        now, later = at_launch(level, k), at_launch(level, k + 1)
        for f in range(frames - STAR_SLACK, frames + STAR_SLACK + 1):
            if not launcher.get("turns", True) and f != frames:
                continue
            start = flight.launch_state(now["bodies"][launcher["body"]], launcher["deg"],
                                        flight.aim_after(f, launcher),
                                        flight.power_after(launcher, push), flights[k][2])
            o = flight.fly(now["bodies"], start, [], bounds(level), flights[k][2], launcher["body"],
                           rocks(level), switched_off(level, k), sharks[k])
            t1 = flights[k][2] + o[4]
            start = flight.launch_state(later["bodies"][nxt["body"]], nxt["deg"],
                                        flight.aim_after(nframes, nxt),
                                        flight.power_after(nxt, npush), t1)
            got = flight.fly(later["bodies"], start, [], bounds(level), t1, nxt["body"],
                             rocks(level), switched_off(level, k + 1), o.shark)[:2]
            assert got == ("land", target), \
                f"level {n + 1}: aiming launch {k + 1} {f - frames} frames off makes launch {k + 2} end {got}"
    stars = []
    for k, fraction in level["space_stars"]:
        path = flights[k][0]
        stars.append(path[int(len(path) * fraction)])
    for i, (x, y) in enumerate(stars):
        for b in bodies:
            if b.get("orbit"):
                continue  # a moon sweeps past stars; only still planets could hide one
            for bx, by in [flight.body_pos(b, 0.0)] + ([b["slide"]] if b.get("slide") else []):
                d = math.hypot(x - bx, y - by)
                if b.get("hollow"):
                    # Inside a shell is open space; only its wall hides a star.
                    assert abs(d - b["r"] + flight.WALL / 2) > flight.WALL / 2 + 0.8, \
                        f"level {n + 1}: star {i} in a shell's wall"
                else:
                    assert d > b["r"] + 0.8, f"level {n + 1}: star {i} in a planet"
    for i, ((k, _), (x, y)) in enumerate(zip(level["space_stars"], stars)):
        li, frames, push = plan[k]
        t0 = flights[k][2]
        launcher = level["launchers"][li]
        if not launcher.get("turns", True):
            continue
        now = at_launch(level, k)["bodies"]
        b = now[launcher["body"]]
        for f in range(frames - STAR_SLACK, frames + STAR_SLACK + 1):
            start = flight.launch_state(b, launcher["deg"], flight.aim_after(f, launcher),
                                        flight.power_after(launcher, push), t0)
            path = flight.fly(now, start, [], bounds(level), t0, launcher["body"],
                              rocks(level), switched_off(level, k), sharks[k])[3]
            near = min(math.hypot(px - x, py - y) for px, py in path)
            assert near < flight.STAR_REACH * 0.8, \
                f"level {n + 1}: aiming {f - frames} frames off passes star {i} by {near:.2f}"
    return stars, flights


def steps_for(level, flights):
    """`sindri play run` steps that finish the level with every star."""
    bodies = level["bodies"]
    steps = ["wait:0.3"]
    clock = 0.3
    walk_stars = list(level["walk_stars"])

    def go(step, seconds):
        nonlocal clock
        steps.append(step)
        clock += seconds

    done = []  # the flips made so far
    for k, (li, frames, push) in enumerate(launches(level)):
        launcher = level["launchers"][li]
        # Planets slid by levers already pulled stand at their tracks' other ends.
        bodies = at_launch(dict(level, flips=done), k)["bodies"]
        # Where things stand: the world has moved only while rockets flew.
        world = flights[k][2]
        for w in [w for w in walk_stars if w[0] == launcher["body"]]:
            (x, y), _ = on_surface(bodies[w[0]], w[1], star_height(w), world)
            go(f"place:hero={x:.3f},{y:.3f}", 1 / 60)
            go("wait:0.4", 0.4)
            walk_stars.remove(w)
        for kind in ("batteries", "friends"):
            for bi, deg, before in level.get(kind, []):
                if before == k:
                    (x, y), _ = on_surface(bodies[bi], deg, HALF_HEIGHT, world)
                    go(f"place:hero={x:.3f},{y:.3f}", 1 / 60)
                    go("wait:0.4", 0.4)
        for sw, before in level.get("flips", []):
            if before != k:
                continue
            switch = level["switches"][sw]
            for w in [w for w in walk_stars if w[0] == switch["body"]]:
                (x, y), _ = on_surface(bodies[w[0]], w[1], star_height(w), world)
                go(f"place:hero={x:.3f},{y:.3f}", 1 / 60)
                go("wait:0.4", 0.4)
                walk_stars.remove(w)
            (x, y), _ = on_surface(bodies[switch["body"]], switch["deg"], HALF_HEIGHT, world)
            go(f"place:hero={x:.3f},{y:.3f}", 1 / 60)
            go("wait:0.4", 0.4)
            go("key:Space", 1 / 60)
            go("wait:0.2", 0.2)
            done.append((sw, k))
            if switch.get("moves"):
                # The planet slides; the rocket waits for it.
                go("wait:1.7", 1.7)
                bodies = at_launch(dict(level, flips=done), k)["bodies"]
        (x, y), _ = on_surface(bodies[launcher["body"]], launcher["deg"], HALF_HEIGHT, world)
        go(f"place:hero={x:.3f},{y:.3f}", 1 / 60)
        go("wait:0.4", 0.4)
        go("key:Space", 1 / 60)
        go("wait:0.2", 0.2)
        if frames:
            key = "D" if frames > 0 else "A"
            go(f"hold:{key}", 0)
            go(f"wait:{abs(frames) / 60:.4f}", abs(frames) / 60)
            go(f"release:{key}", 0)
        if push:
            key = "E" if push > 0 else "Q"
            go(f"hold:{key}", 0)
            go(f"wait:{abs(push) / 60:.4f}", abs(push) / 60)
            go(f"release:{key}", 0)
        go("key:Space", 1 / 60)
        go(f"wait:{flights[k][1] + 0.6:.2f}", flights[k][1] + 0.6)
        if level["bodies"][launcher["body"]].get("recoil") and not comes_back(level, k):
            # The world it left is kicked along its track: wait for it.
            go("wait:1.7", 1.7)
        if comes_back(level, k):
            # The rocket rang the buttons or hit the boss and came back: wait
            # for what moves, and step off the launcher again.
            go("wait:1.7", 1.7)
            go("key:S", 1 / 60)
            go("wait:0.3", 0.3)
            done += [(sw, k) for sw in thrown(level, k + 1) if sw not in thrown(level, k)]
    if not level["solution"]:
        # Crossed on foot: the stars are on the way, and the steps say how.
        for step in level["walk_steps"]:
            if isinstance(step, tuple):
                (x, y), _ = on_surface(bodies[step[1]], step[2], HALF_HEIGHT)
                step = f"place:hero={x:.3f},{y:.3f}"
            steps.append(step)
        walk_stars = []
    assert not walk_stars, "a walk star is on a planet the solution never stands on"
    if level.get("rush"):
        # The tests are quick; a player gets the same time, so make sure
        # there is plenty to spare beyond the bare moves.
        allowed = level["rush"] + flight.CLOCK_BONUS * len(level.get("clocks", []))
        spare = 3.0 + 4.0 * len(level["solution"]) + 4.0 * len(level.get("flips", []))
        assert clock + spare <= allowed, \
            f"{level['title']}: the solution takes {clock:.1f} s of {allowed} s"
    total = len(level["walk_stars"]) + len(level["space_stars"])
    steps += ["expect:won=1", f"expect:stars={total}", "wait:1.5", "shot"]
    if level["id"] in (4, 68, 67):
        next_level = LEVELS[LEVELS.index(level) + 1]["id"]
        steps += ["key:N", "wait:0.3", f"expect:scene=level-{next_level}.scene"]
    if level.get("homecoming"):
        steps += ["expect:rescued=1", "click:next-button", "wait:0.4", "expect:scene=title.scene"]
    return " ".join(steps)


def star_height(w):
    """How high above its planet's surface a walk star floats."""
    return w[2] if len(w) > 2 else 0.6


def rocket_look(s, prefix, parent, size, lift=0.55):
    """A small white rocket, nose up, its base `lift` above the parent's origin."""
    k = size
    s.add(f"{prefix}-fins", "Rocket Fins", transform(0, (lift - 0.3) * k, 0, 0.9 * k, 0.45 * k),
          parent=parent, look=shape("polygon", (0.85, 0.2, 0.3), (0.3, 0.05, 0.1), 0.06,
                                   layer=8, count=3.0))
    s.add(f"{prefix}-body", "Rocket Body", transform(0, lift * k, 0, 0.5 * k, 1.2 * k),
          parent=parent, look=shape("ellipse", (0.94, 0.94, 0.98), (0.3, 0.32, 0.45), 0.06,
                                   layer=9))
    s.add(f"{prefix}-window", "Rocket Window",
          transform(0, (lift + 0.2) * k, 0, 0.24 * k, 0.24 * k),
          parent=parent, look=shape("ellipse", (0.35, 0.8, 1.0), (0.3, 0.32, 0.45), 0.15,
                                   layer=10))


def rock_points(rng):
    """A lumpy outline round a unit circle."""
    pts = []
    for k in range(9):
        a = k / 9 * math.tau
        d = 0.5 * rng.uniform(0.85, 1.12)
        pts.append([round(math.cos(a) * d, 4), round(math.sin(a) * d, 4)])
    return pts


def space_shark(s, x, y):
    """A space shark, facing right: body, fin, tail, an eye and a grin."""
    shark = s.add("shark", "Shark", transform(x, y, 0.35), tags=["shark"],
                  brain=script("scripts/game.decay", "Shark", ghost_name="Shark Ghost"))
    hide = (0.45, 0.55, 0.72)
    edge = (0.18, 0.22, 0.32)
    s.add("shark-tail", "Shark Tail", transform(-0.75, 0, 0, 0.6, 0.7, math.pi / 2), parent=shark,
          look=shape("polygon", hide, edge, 0.08, layer=8, count=3.0))
    s.add("shark-fin", "Shark Fin", transform(-0.05, 0.38, 0, 0.45, 0.45), parent=shark,
          look=shape("polygon", hide, edge, 0.08, layer=8, count=3.0))
    s.add("shark-body", "Shark Body", transform(0, 0, 0, 1.5, 0.75), parent=shark,
          look=shape("ellipse", hide, edge, 0.06, layer=9))
    s.add("shark-belly", "Shark Belly", transform(0.1, -0.14, 0, 1.0, 0.32), parent=shark,
          look=shape("ellipse", (0.85, 0.88, 0.92), layer=9))
    s.add("shark-eye", "Shark Eye", transform(0.42, 0.1, 0, 0.16, 0.16), parent=shark,
          look=shape("ellipse", (1, 1, 1), (0.1, 0.1, 0.1), 0.25, layer=10))
    for j in range(3):
        s.add(f"shark-tooth-{j}", "Shark Tooth", transform(0.5 + j * 0.08, -0.08, 0, 0.08, 0.1,
                                                            math.pi),
              parent=shark, look=shape("polygon", (1, 1, 1), layer=10, count=3.0))
    s.add("shark-ghost", "Shark Ghost", transform(x, y, 0.3, 1.5, 0.75), tags=["ghost"],
          look=ghost_look())


def ghost_look():
    """A faint outline: where a moving thing will be when the aimed flight ends."""
    return shape("ellipse", (1, 1, 1, 0.06), (1.0, 0.85, 0.6, 0.6), 0.08, layer=7)


def asteroids(s, rng, level):
    for i, b in enumerate(level.get("belts", [])):
        # A faint ring along the belt, so its rocks' way round can be read.
        k = 2 * b["radius"]
        s.add(f"belt-{i}", "Belt Path", transform(b["x"], b["y"], 0.0, k, k),
              look=shape("ellipse", (1, 1, 1, 0), (0.75, 0.75, 0.9, 0.16), 0.07 / k, layer=1))
        if b["radius"] < 2.5:
            # A small belt turns round a hub, like the blades of a windmill.
            s.add(f"belt-{i}-hub", "Belt Hub", transform(b["x"], b["y"], 0.0, 0.45, 0.45),
                  look=shape("ellipse", (0.45, 0.43, 0.5), (0.25, 0.24, 0.3), 0.12, layer=6))
    for i, rock in enumerate(rocks(level)):
        ox, oy, radius, speed, phase = rock["orbit"]
        x, y = flight.rock_pos(rock, 0.0)
        k = 2 * rock["size"]
        grey = rng.uniform(0.5, 0.62)
        rid = f"rock-{i}"
        s.add(rid, "Rock", transform(x, y, 0.0, k, k, rng.uniform(0, math.tau)), tags=["rock"],
              look=shape("polygon", (grey, grey * 0.94, grey * 0.9),
                         (grey * 0.45, grey * 0.42, grey * 0.4), 0.08,
                         layer=6, points=rock_points(rng)),
              brain=script("scripts/game.decay", "Rock", size=rock["size"], orbit_x=float(ox),
                           ghost_name=f"Rock Ghost {i}" if speed else "",
                           orbit_y=float(oy), orbit_radius=float(radius),
                           orbit_speed=float(speed), orbit_phase=round(phase, 6),
                           tumble=round(rng.uniform(-1.2, 1.2), 3)))
        if speed:
            s.add(f"{rid}-ghost", f"Rock Ghost {i}", transform(x, y, 0.3, k, k), tags=["ghost"],
                  look=ghost_look())
        for j in range(2):
            a = rng.uniform(0, math.tau)
            d = rng.uniform(0.1, 0.25)
            c = rng.uniform(0.14, 0.22)
            s.add(f"{rid}-crater-{j}", "Rock Crater",
                  transform(math.cos(a) * d, math.sin(a) * d, 0.0, c, c), parent=rid,
                  look=shape("ellipse", (grey * 0.75, grey * 0.72, grey * 0.7), layer=6))


def hero(s, b, deg, level):
    min_x, min_y, max_x, max_y = bounds(level)
    (hx, hy), turn = on_surface(b, deg, HALF_HEIGHT)
    s.add("hero", "Hero", transform(hx, hy, 0.6, 1.0, 1.0, turn),
          brain=script("scripts/hero.decay", "Hero", min_x=min_x, min_y=min_y,
                       max_x=max_x, max_y=max_y))
    look = s.add("hero-look", "Hero Look", transform(0, 0, 0), parent="hero")
    astronaut(s, "hero", look, (0.97, 0.97, 1.0), (1.0, 0.4, 0.5))
    # Dust kicked up at Pip's feet on a jump or a landing.
    s.add("hero-dust", "Hero Dust", transform(0, -0.4, 0), parent="hero",
          dust=particles(playing=False, rate=0.0, lifetime=0.5, speed=1.2, spread=120,
                         drag=3.0, size=0.25, size_end=0.05, layer=10,
                         colors=((0.9, 0.9, 1.0, 0.6), (0.9, 0.9, 1.0, 0.0))))
    # Shown while carrying a battery, and once a stranded friend is found.
    battery_look(s, s.add("hero-battery", "Hero Battery", transform(-0.42, 0.05, 0, 0.8, 0.8),
                          parent=look), layer=10)
    buddy = s.add("hero-buddy", "Hero Buddy", transform(-0.75, -0.08, 0, 0.75, 0.75), parent=look)
    astronaut(s, "hero-buddy", buddy, FRIEND, (0.4, 0.9, 1.0), layer=7)


# A stranded astronaut's suit.
FRIEND = (1.0, 0.7, 0.3)


def astronaut(s, prefix, parent, suit, antenna, layer=11):
    """Pip, or a friend: a pack, a suit, a visor and an antenna."""
    s.add(f"{prefix}-pack", "Astronaut Pack", transform(-0.26, 0.0, 0, 0.22, 0.5), parent=parent,
          look=shape("rect", (0.55, 0.6, 0.75), (0.12, 0.12, 0.2), 0.1,
                     layer=layer, corner_radius=0.3))
    s.add(f"{prefix}-body", "Astronaut Body", transform(0, -0.08, 0, 0.5, 0.62), parent=parent,
          look=shape("rect", suit, (0.12, 0.12, 0.2), 0.08, layer=layer + 1, corner_radius=0.45))
    s.add(f"{prefix}-visor", "Astronaut Visor", transform(0.1, 0.07, 0, 0.32, 0.22),
          parent=parent, look=shape("ellipse", (0.2, 0.75, 0.95), (0.12, 0.12, 0.2), 0.12,
                                    layer=layer + 2))
    s.add(f"{prefix}-antenna", "Astronaut Antenna", transform(-0.1, 0.36, 0, 0.12, 0.12),
          parent=parent, look=shape("ellipse", antenna, layer=layer + 2))


def battery_look(s, parent, layer=6):
    """A glowing power cell, standing on end."""
    s.add(f"{parent}-glow", "Battery Glow", transform(0, 0, 0, 0.7, 0.8), parent=parent,
          look=shape("ellipse", (0.6, 1.0, 0.4, 0.25), layer=layer, blend="add"))
    s.add(f"{parent}-cell", "Battery Cell", transform(0, 0, 0, 0.26, 0.42), parent=parent,
          look=shape("rect", (0.45, 0.85, 0.35), (0.1, 0.25, 0.1), 0.1, layer=layer,
                     corner_radius=0.2))
    s.add(f"{parent}-cap", "Battery Cap", transform(0, 0.25, 0, 0.12, 0.08), parent=parent,
          look=shape("rect", (0.85, 0.85, 0.9), layer=layer))
    s.add(f"{parent}-bolt", "Battery Bolt", transform(0, 0, 0, 0.12, 0.2), parent=parent,
          look=shape("polygon", (1.0, 0.95, 0.4), layer=layer, count=3.0))


def hud(s, n, level):
    """The level's screen: a card at the top with its name, stars and rockets;
    menu and restart in the top corners; the controls along the bottom; and
    the card that comes up at the end. Where each goes and how it looks is
    `ui.weave`'s; the values here are a plain fallback."""
    s.add("hud", "Hud", hud=script("scripts/hud.decay", "Hud", level=float(n + 1),
                                    label=level["label"], title=level["title"],
                                    hint=level["hint"], rush=float(level.get("rush", 0))))
    s.add("top-panel", "Top Panel", transform(0, 0.855, 0, 0.7, 0.21), classes=["top-card"],
          panel=ui_shape((0.05, 0.04, 0.14, 0.75), radius=0.25),
          layout={"sindri.ui.layout": {"direction": "column", "spacing": 0.0,
                                       "justify": "center", "align": "center"}})
    s.add("level-title", "Level Title", transform(0, 0, 0, 0.66, 0.07), parent="top-panel",
          classes=["level-title"], label=text("", 0.05, (1.0, 1.0, 1.0)))
    s.add("stat-row", "Stat Row", transform(0, 0, 0, 0.66, 0.06), parent="top-panel",
          classes=["stat-row"], panel=ui_shape((0, 0, 0, 0)),
          layout={"sindri.ui.layout": {"direction": "row", "spacing": 0.0,
                                       "justify": "center", "align": "center"}})
    s.add("star-count", "Star Count", transform(0, 0, 0, 0.3, 0.06), parent="stat-row",
          classes=["stat", "stars"], label=text("STARS {}/{}", 0.045, (1.0, 0.86, 0.3)))
    s.add("rocket-count", "Rocket Count", transform(0, 0, 0, 0.3, 0.06), parent="stat-row",
          classes=["stat", "rockets"], label=text("ROCKETS {}", 0.045, (0.7, 0.95, 0.9)))
    s.add("message", "Message", transform(0, 0.62, 0, 1.6, 0.07), classes=["message"],
          label=text("", 0.042, (1.0, 1.0, 1.0)))
    s.add("clock-label", "Clock Label", transform(0, 0.71, 0, 0.8, 0.07), classes=["clock"],
          label=text("HOME LEAVES IN {}", 0.05, (1.0, 0.6, 0.3)))
    s.add("debug-label", "Debug Label", transform(0, 0.55, 0, 1.6, 0.04), classes=["debug"],
          label=text("", 0.028, (0.6, 0.65, 0.75)))
    s.button("menu-button", "Menu Button", -0.46, 0.9, 0.14, 0.1, "MENU", size=0.035,
             classes=["corner", "menu"])
    s.button("restart-button", "Restart Button", 0.46, 0.9, 0.14, 0.1, "R", size=0.05,
             classes=["corner", "restart"])
    s.button("left-button", "Left Button", -0.42, -0.82, 0.2, 0.2, "<", size=0.07,
             classes=["pad", "left"])
    s.button("right-button", "Right Button", -0.16, -0.82, 0.2, 0.2, ">", size=0.07,
             classes=["pad", "right"])
    s.button("jump-button", "Jump Button", 0.32, -0.82, 0.36, 0.2, "JUMP", size=0.06,
             classes=["primary", "jump"])
    s.button("out-button", "Out Button", 0.32, -0.6, 0.2, 0.1, "OUT", size=0.04,
             classes=["small", "out"])
    # Shown on adjustable launchers only.
    s.button("less-button", "Less Button", -0.42, -0.6, 0.2, 0.1, "-", size=0.06,
             classes=["small", "less"])
    s.button("more-button", "More Button", -0.16, -0.6, 0.2, 0.1, "+", size=0.06,
             classes=["small", "more"])
    s.add("power-label", "Power Label", transform(-0.29, -0.49, 0, 0.5, 0.05), classes=["power"],
          label=text("POWER {}%", 0.04, (1.0, 0.75, 0.4)))

    s.add("done-panel", "Done Panel", transform(0, 0, 0))
    done_classes = ["done-card"]
    if level.get("homecoming"):
        done_classes.append("homecoming-card")
    s.add("done-back", "Done Back", transform(0, 0.13, 0, 1.1, 0.5), parent="done-panel",
          classes=done_classes, panel=ui_shape((0.05, 0.04, 0.14, 0.9), layer=130, radius=0.12),
          layout={"sindri.ui.layout": {"direction": "column", "spacing": 0.03,
                                       "justify": "center", "align": "center"}})
    s.add("done-title", "Done Title", transform(0, 0, 0, 1.0, 0.09), parent="done-back",
          classes=["done-title"], label=text("HOME!", 0.06, (1.0, 0.86, 0.3), layer=131))
    s.add("done-detail", "Done Detail", transform(0, 0, 0, 1.0, 0.06), parent="done-back",
          classes=["done-detail"], label=text("", 0.045, (1.0, 1.0, 1.0), layer=131))
    s.add("done-actions", "Done Actions", transform(0, 0, 0, 1.0, 0.14), parent="done-back",
          classes=["done-actions"], panel=ui_shape((0, 0, 0, 0), layer=131),
          layout={"sindri.ui.layout": {"direction": "row", "spacing": 0.08,
                                       "justify": "center", "align": "center"}})
    for id, name, x, label, kind in [("retry-button", "Retry Button", -0.2, "RETRY", "secondary"),
                                     ("next-button", "Next Button", 0.2, "NEXT", "primary")]:
        s.button(id, name, 0, 0, 0.32, 0.12, label, size=0.05, fill=(1.0, 1.0, 1.0, 0.18),
                 classes=[kind, "done-button"], parent="done-actions", layer=132)

    # The pause card, over a dimmed level: the same card as the end's, with a
    # way back to the level select, a restart, and the way back in.
    s.add("pause-panel", "Pause Panel", transform(0, 0, 0))
    s.add("pause-scrim", "Pause Scrim", transform(0, 0, 0, 4.0, 2.0), parent="pause-panel",
          classes=["scrim"], panel=ui_shape((0.02, 0.02, 0.08, 0.6), layer=125, radius=0.0))
    s.add("pause-back", "Pause Back", transform(0, 0.13, 0, 1.2, 0.5), parent="pause-panel",
          classes=["done-card", "pause-card"],
          panel=ui_shape((0.05, 0.04, 0.14, 0.9), layer=130, radius=0.12),
          layout={"sindri.ui.layout": {"direction": "column", "spacing": 0.03,
                                       "justify": "center", "align": "center"}})
    s.add("pause-title", "Pause Title", transform(0, 0, 0, 1.0, 0.09), parent="pause-back",
          classes=["done-title"], label=text("PAUSED", 0.06, (1.0, 0.86, 0.3), layer=131))
    s.add("pause-detail", "Pause Detail", transform(0, 0, 0, 1.0, 0.06), parent="pause-back",
          classes=["done-detail"], label=text("", 0.045, (1.0, 1.0, 1.0), layer=131))
    s.add("pause-actions", "Pause Actions", transform(0, 0, 0, 1.1, 0.14), parent="pause-back",
          classes=["done-actions", "pause-actions"], panel=ui_shape((0, 0, 0, 0), layer=131),
          layout={"sindri.ui.layout": {"direction": "row", "spacing": 0.05,
                                       "justify": "center", "align": "center"}})
    for id, name, label, kind in [("levels-button", "Levels Button", "LEVELS", "secondary"),
                                  ("again-button", "Again Button", "RESTART", "secondary"),
                                  ("resume-button", "Resume Button", "RESUME", "primary")]:
        s.button(id, name, 0, 0, 0.32, 0.12, label, size=0.05, fill=(1.0, 1.0, 1.0, 0.18),
                 classes=[kind, "done-button"], parent="pause-actions", layer=132)


def body_name(level, i):
    b = level["bodies"][i]
    return "Home" if i == level["home"] else (f"Sun {i}" if b.get("sun") else f"Planet {i}")


def track_point(b, e):
    """Where a sliding planet is, `e` of the way along its track (as Body works it out)."""
    (x0, y0), (x1, y1) = (b["x"], b["y"]), b["slide"]
    bow = math.sin(math.pi * e) * b.get("swing", 0.0)
    return (x0 + (x1 - x0) * e - (y1 - y0) * bow, y0 + (y1 - y0) * e + (x1 - x0) * bow)


RECOIL_TRACK = (1.0, 0.4, 0.3, 0.7)   # a recoil planet's rail is red


def track(s, pid, b):
    """The rail a sliding planet runs along, and a faint outline at each end."""
    (x0, y0), (x1, y1) = (b["x"], b["y"]), b["slide"]
    length = math.hypot(x1 - x0, y1 - y0) * (1 + 2 * abs(b.get("swing", 0.0)))
    count = max(2, int(length / 0.45))
    for j in range(count + 1):
        x, y = track_point(b, j / count)
        ax, ay = track_point(b, min(1.0, j / count + 0.01))
        bx, by = track_point(b, max(0.0, j / count - 0.01))
        turn = math.atan2(ay - by, ax - bx)
        s.add(f"{pid}-track-{j}", "Track", transform(x, y, -0.5, 0.22, 0.07, turn),
              look=shape("rect", RECOIL_TRACK if b.get("recoil") else (1.0, 0.8, 0.35, 0.55),
                         layer=1, corner_radius=0.5))
    ends = [(x0, y0)] if b.get("swapped") else [(x0, y0), (x1, y1)]
    for j, (x, y) in enumerate(ends):
        s.add(f"{pid}-end-{j}", "Track End", transform(x, y, -0.5, 2 * b["r"] + 0.3, 2 * b["r"] + 0.3),
              look=shape("ellipse", (0, 0, 0, 0), (1.0, 0.8, 0.35, 0.5), 0.025, layer=1))


def level_scene(n, level):
    rng = random.Random(100 + n)
    s = Scene(f"{n + 1}  {level['title']}")
    bodies = level["bodies"]
    min_x, min_y, max_x, max_y = bounds(level)
    environment(s, level["theme"]["space"])
    s.add("camera", "Camera", transform((min_x + max_x) / 2, (min_y + max_y) / 2, 10.0),
          cam={"sindri.camera": {"projection": "orthographic", "vertical_size": 20.0,
                                 "near": 0.1, "far": 100.0, "fit": "shorter"}},
          # Shake only: Follow moves, turns and zooms the camera itself.
          shake={"sindri.camera.behavior": {"shake": {"strength": 0.25, "frequency": 40.0,
                                                      "decay": 2.5}}},
          follow=script("scripts/world.decay", "Follow",
                        overview_x=round((min_x + max_x) / 2, 3),
                        overview_y=round((min_y + max_y) / 2, 3),
                        **({"homecoming": True} if level.get("homecoming") else {}),
                        # Tall levels leave room above and below for the interface.
                        overview_size=round(max(max_x - min_x + 3.0,
                                                (max_y - min_y) * 1.3 + 2.0), 3)))
    sky(s, rng, min_x - 16, min_y - 16, max_x + 16, max_y + 16, 220, level["theme"])

    if level.get("homecoming"):
        home = bodies[level["home"]]
        party = s.add("homecoming", "Homecoming", transform(home["x"], home["y"], 0))
        for name, angle, suit, antenna in [
            ("pip", 112, (0.97, 0.97, 1.0), (1.0, 0.4, 0.5)),
            ("friend", 68, FRIEND, (0.4, 0.9, 1.0)),
        ]:
            (x, y), turn = on_surface(dict(home, x=0, y=0), angle, 0.43)
            guest = s.add(f"homecoming-{name}", name, transform(x, y, 0, 1, 1, turn),
                          parent=party)
            astronaut(s, f"homecoming-{name}", guest, suit, antenna)

    for i, b in enumerate(bodies):
        pid = f"planet-{i}"
        home = i == level["home"]
        name = body_name(level, i)
        targeted = any(sw["target"] == i and not sw.get("moves")
                       for sw in level.get("switches", []))
        props = dict(density=b.get("density", 1.0), sun=bool(b.get("sun")), home=home,
                     hollow=bool(b.get("hollow")), door=float(b.get("door", 0.0)),
                     door_width=float(b.get("door_width", 50.0)),
                     ice=bool(b.get("ice")), hole=bool(b.get("hole")),
                     bouncy=bool(b.get("bouncy")),
                     spin=float(b.get("spin", 0.0)), starts_off=bool(b.get("off")),
                     field_name=f"{name} Field" if targeted else "")
        if b.get("orbit"):
            ox, oy, rad, speed, phase = b["orbit"]
            props.update(orbit_x=ox, orbit_y=oy, orbit_radius=rad, orbit_speed=speed,
                         orbit_phase=phase, ghost_name=f"{name} Ghost")
            x, y = flight.body_pos(b, 0.0)
            s.add(f"{pid}-ghost", f"{name} Ghost", transform(x, y, 0.3, 2 * b["r"], 2 * b["r"]),
                  tags=["ghost"], look=shape("ellipse", (1, 1, 1, 0.04), (1.0, 0.85, 0.6, 0.5),
                                             0.04 / b["r"], layer=7))
        if b.get("slide"):
            props.update(slides=True, slide_x=float(b["slide"][0]), slide_y=float(b["slide"][1]),
                         swing=float(b.get("swing", 0.0)), recoil=bool(b.get("recoil")))
            # Where two planets swap, each draws only the end it starts at.
            swapped = any(o is not b and o.get("slide") == (b["x"], b["y"]) for o in bodies)
            if not b.get("ridden"):
                track(s, pid, dict(b, swapped=swapped))
        if b.get("spots"):
            b = dict(b, name=name)
            props.update(boss=True, turn=float(b.get("turn", 0.0)), mouth_name=f"{name} Mouth")
            if b.get("rider") is not None:
                props.update(rider_name=body_name(level, b["rider"]))
        planet(s, rng, pid, name, b, ["planet"], script("scripts/game.decay", "Body", **props))
        if b.get("spots"):
            boss_face(s, pid, name, b)
        if targeted:
            # The pull a switch turns on and off, drawn as a ring round the planet.
            k = 1 + 3.2 / (2 * b["r"])
            s.add(f"{pid}-field", f"{name} Field", transform(0, 0, 0.0, k, k), parent=pid,
                  look=shape("ellipse", (0.4, 0.9, 1.0, 0.07), (0.5, 0.95, 1.0, 0.55), 0.012,
                             layer=1))
        if home:
            # A flag on top, in the planet's own unit circle.
            s.add(f"{pid}-pole", "Home Pole", transform(0, 0.62, 0, 0.03, 0.25),
                  parent=pid, look=shape("rect", (0.95, 0.95, 1.0), layer=4))
            s.add(f"{pid}-flag", "Home Flag", transform(0.07, 0.7, 0, 0.13, 0.09),
                  parent=pid, look=shape("rect", (1.0, 0.86, 0.3), layer=4))

    for i, l in enumerate(level["launchers"]):
        b = bodies[l["body"]]
        (x, y), turn = on_surface(b, l["deg"], 0.05)
        lid = f"launcher-{i}"
        s.add(lid, f"Launcher {i}", transform(x, y, 0.0, 1.0, 1.0, turn), tags=["launcher"],
              brain=script("scripts/world.decay", "Launcher", power=l["power"],
                           min_power=float(l.get("min_power", 0.0)),
                           max_power=float(l.get("max_power", 0.0)),
                           turns=l.get("turns", True),
                           deg=float(l["deg"]),
                           rocket_name=f"Launcher {i} Rocket", arrow_name=f"Launcher {i} Arrow",
                           dead=bool(l.get("dead")),
                           ghost_name=f"Launcher {i} Ghost" if b.get("spin") else "",
                           dead_name=f"Launcher {i} Dead" if l.get("dead") else ""))
        if b.get("spin"):
            # Where it will point once the aimed flight is over, as an arrow.
            ghost = s.add(f"{lid}-ghost", f"Launcher {i} Ghost", transform(x, y, 0.3, 1, 1, turn),
                          tags=["ghost"])
            s.add(f"{lid}-ghost-line", "Ghost Line", transform(0, 1.3, 0, 0.08, 2.2), parent=ghost,
                  look=shape("rect", (1.0, 0.85, 0.6, 0.6), layer=7))
            s.add(f"{lid}-ghost-head", "Ghost Head", transform(0, 2.5, 0, 0.45, 0.45),
                  parent=ghost, look=shape("polygon", (1.0, 0.85, 0.6, 0.7), layer=7, count=3.0))
        if l.get("dead"):
            # A red light on the pad while it has no power.
            s.add(f"{lid}-dead", f"Launcher {i} Dead", transform(0.38, 0.22, 0, 0.2, 0.2),
                  parent=lid, look=shape("ellipse", (1.0, 0.3, 0.3), (0.3, 0.05, 0.05), 0.12,
                                         layer=6))
        s.add(f"{lid}-base", "Launcher Base", transform(0, 0.06, 0, 1.0, 0.18), parent=lid,
              look=shape("rect", (0.25, 0.95, 0.85), (0.05, 0.35, 0.35), 0.08,
                         layer=5, corner_radius=0.3))
        arrow = s.add(f"{lid}-arrow", f"Launcher {i} Arrow", transform(0, 0.2, 0), parent=lid)
        s.add(f"{lid}-arrow-line", "Aim Line", transform(0, 1.6, 0, 0.06, 1.6), parent=arrow,
              look=shape("rect", (1.0, 1.0, 1.0, 0.5), layer=4))
        s.add(f"{lid}-arrow-head", "Aim Head", transform(0, 2.5, 0, 0.3, 0.3), parent=arrow,
              look=shape("polygon", (1.0, 1.0, 1.0, 0.7), layer=4, count=3.0))
        rocket = s.add(f"{lid}-rocket", f"Launcher {i} Rocket", transform(0, 0.15, 0), parent=lid)
        rocket_look(s, rocket, rocket, 0.75)

    for i, sw in enumerate(level.get("switches", [])):
        b = bodies[sw["body"]]
        (x, y), turn = on_surface(b, sw["deg"], 0.05)
        sid = f"switch-{i}"
        tname = body_name(level, sw["target"])
        s.add(sid, f"Switch {i}", transform(x, y, 0.0, 1.0, 1.0, turn),
              tags=["button" if sw.get("button") else "switch"],
              brain=script("scripts/world.decay", "Switch", deg=float(sw["deg"]),
                           moves=bool(sw.get("moves")),
                           also_name=body_name(level, sw["also"]) if "also" in sw else "",
                           button=bool(sw.get("button")),
                           cap_name=f"Button {i} Cap" if sw.get("button") else "",
                           target_name=tname, on_name=f"Switch {i} On",
                           off_name=f"Switch {i} Off"))
        light = transform(0, 0.68, 0, 0.32, 0.32)
        if sw.get("button"):
            # A big button for a rocket to land on.
            s.add(f"{sid}-plate", "Button Plate", transform(0, 0.08, 0, 1.3, 0.16), parent=sid,
                  look=shape("rect", (0.75, 0.78, 0.85), (0.2, 0.2, 0.3), 0.08, layer=5,
                             corner_radius=0.4))
            s.add(f"{sid}-cap", f"Button {i} Cap", transform(0, 0.2, 0, 0.9, 0.3), parent=sid,
                  look=shape("ellipse", (1.0, 0.35, 0.55), (0.45, 0.1, 0.2), 0.08, layer=6))
            light = transform(0.55, 0.14, 0, 0.18, 0.18)
        else:
            s.add(f"{sid}-post", "Switch Post", transform(0, 0.3, 0, 0.12, 0.6), parent=sid,
                  look=shape("rect", (0.75, 0.78, 0.85), (0.2, 0.2, 0.3), 0.08, layer=5,
                             corner_radius=0.3))
        # A lever's light is the gold of its track, then violet once pulled.
        lights = [("on", (0.35, 1.0, 0.85)), ("off", (1.0, 0.35, 0.35))]
        if sw.get("moves"):
            lights = [("on", (1.0, 0.8, 0.35)), ("off", (0.75, 0.45, 1.0))]
        for state, rgb in lights:
            s.add(f"{sid}-{state}", f"Switch {i} {state.title()}", light, parent=sid,
                  look=shape("ellipse", rgb, (0.2, 0.2, 0.3), 0.1, layer=6))
    for i, (bi, deg, _) in enumerate(level.get("batteries", [])):
        (x, y), turn = on_surface(bodies[bi], deg, 0.35)
        cell = s.add(f"battery-{i}", "Battery", transform(x, y, 0.0, 1.0, 1.0, turn),
                     tags=["battery"])
        battery_look(s, cell)
    for i, (bi, deg, _) in enumerate(level.get("friends", [])):
        (x, y), turn = on_surface(bodies[bi], deg, HALF_HEIGHT)
        friend = s.add(f"friend-{i}", "Stranded Friend", transform(x, y, 0.0, 1.0, 1.0, turn),
                       tags=["friend"])
        astronaut(s, f"friend-{i}", friend, FRIEND, (0.4, 0.9, 1.0))
        s.add(f"friend-{i}-help", "Help Sign", transform(0.0, 0.85, 0, 0.3, 0.3), parent=friend,
              look=shape("ellipse", (1.0, 0.86, 0.3, 0.8), layer=14),
              spin=script("scripts/world.decay", "Spinner", speed=0.0))

    asteroids(s, rng, level)
    for i, w in enumerate(level.get("winds", [])):
        wind(s, i, w, rng)
    for i, pair in enumerate(level.get("wormholes", [])):
        wormhole(s, i, pair)
    if level.get("shark"):
        space_shark(s, *level["shark"])
    stars, flights = solve(n, level)
    for i, w in enumerate(level["walk_stars"]):
        # A star stays put, so it never sits on a world that moves.
        assert not bodies[w[0]].get("slide"), f"level {n + 1}: walk star {i} on a sliding world"
        (x, y), _ = on_surface(bodies[w[0]], w[1], star_height(w))
        star(s, f"star-walk-{i}", x, y)
    for i, (x, y) in enumerate(stars):
        star(s, f"star-space-{i}", x, y)
    for i, (k, fraction) in enumerate(level.get("clocks", [])):
        path = flights[k][0]
        x, y = path[int(len(path) * fraction)]
        for b in bodies:
            assert math.hypot(x - b["x"], y - b["y"]) > b["r"] + 0.8, f"level {n + 1}: clock {i} in a planet"
        clock(s, f"clock-{i}", x, y)

    for i in range(DOTS):
        s.add(f"dot-{i}", "Dot", transform(0, 0, 0.5, 0.14, 0.14), tags=["dot"],
              look=shape("ellipse", (1.0, 1.0, 1.0, 0.7), layer=7))
    # Where the shown path ends: a green ring where it lands, a red cross where
    # it burns, breaks up or is lost.
    label = text("", 0.48, (0.93, 0.98, 1.0), layer=23)["sindri.ui.text"]
    label["shadow"] = {"offset": [0.04, -0.05], "color": [0, 0, 0, 0.9], "softness": 0.03}
    s.add("shot-outcome", "Shot Outcome", transform(0, 0, 0.5),
          world_text={"sindri.text": label})
    s.add("aim-end-land", "Aim End Land", transform(0, 0, 0.5, 0.7, 0.7),
          look=shape("ellipse", (0.3, 1.0, 0.5, 0.15), (0.4, 1.0, 0.55, 1.0), 0.14, layer=8))
    fail = s.add("aim-end-fail", "Aim End Fail", transform(0, 0, 0.5))
    for j, turn in enumerate((math.pi / 4, -math.pi / 4)):
        s.add(f"aim-end-fail-{j}", "Aim End Cross", transform(0, 0, 0, 0.16, 0.8, turn), parent=fail,
              look=shape("rect", (1.0, 0.35, 0.35), layer=8, corner_radius=0.5))

    ship = s.add("ship", "Ship", transform(0, 0, 0.4))
    s.add("ship-flame", "Ship Flame", transform(0, -0.75, 0, 0.35, 0.6), parent=ship,
          look=shape("ellipse", (1.0, 0.62, 0.15), (1.0, 0.92, 0.4), 0.12, layer=8))
    rocket_look(s, ship, ship, 0.75, lift=0.0)
    # The flame leaves a fading trail, a few sparks for every unit flown.
    s.add("ship-trail", "Ship Trail", transform(0, -0.75, 0), parent=ship,
          trail=particles(rate=0.0, per_distance=7.0, lifetime=0.9, speed=0.2, spread=40,
                          direction=270.0, size=0.32, size_end=0.04, layer=7, glow=True,
                          colors=((1.0, 0.85, 0.4, 0.9), (1.0, 0.45, 0.15, 0.5),
                                  (0.6, 0.3, 0.6, 0.0))))
    # Sparks where a rocket lands or breaks up; the hero moves it there.
    s.add("burst", "Burst", transform(0, 0, 0.4),
          sparks=particles(playing=False, rate=0.0, lifetime=0.7, speed=3.0, speed_spread=0.6,
                           spread=360, drag=2.5, size=0.3, size_end=0.03, layer=8, glow=True,
                           colors=((1.0, 0.95, 0.7, 1.0), (1.0, 0.5, 0.2, 0.0))))

    hero(s, bodies[level["start"][0]], level["start"][1], level)
    hud(s, n, level)
    return s, flights


# The map is a page a world, each with its own scenery, turned with the
# arrows. A page's stops wind along a path, five to a row, in a column narrow
# enough for a phone held upright.
ROW = 5
STEP_X, STEP_Y, TOP = 0.19, 0.17, 0.31

# Each world's scenery: a big world underfoot and a few others in the sky.
# (look, x, y, r)
SCENERY = [
    [(GREEN, 0, -11.5, 6.5), (GREY, -7.8, 4.2, 0.9), (ORANGE, 7.5, 4.5, 1.2),
     (BLUE, -9.5, -1.5, 1.6), (HOME, 9.0, -1.0, 0.8)],
    [(ORANGE, 0, -11.5, 6.5), (GREY, -7.6, 4.4, 1.0), (BLUE, 7.8, 4.6, 1.1),
     (GREY, -9.3, -1.2, 0.6), (HOME, 9.2, -1.4, 0.8)],
    [(ICE, 0, -11.5, 6.5), (TEAL, 7.6, 4.3, 1.5), (PURPLE, -7.8, 4.6, 0.9),
     (ICE, -9.3, -1.5, 1.1)],
    [(PURPLE, 0, -11.5, 6.5), (HOME, 7.6, 4.4, 1.3), (GREY, -7.9, 4.6, 0.8),
     (TEAL, -9.4, -1.4, 1.0)],
    [(TEAL, 0, -11.5, 6.5), (GREEN, 7.7, 4.5, 1.2), (PURPLE, -7.8, 4.4, 1.4),
     (ORANGE, -9.3, -1.3, 0.7)],
    [(GREY, 0, -11.5, 6.5), (ORANGE, -7.6, 4.4, 1.0), (GREY, 7.8, 4.6, 0.6),
     (GREY, 6.4, 3.0, 0.35), (GREY, 9.0, 3.2, 0.3), (GREY, -9.2, -1.0, 0.45),
     (GREY, 9.4, -1.6, 0.4)],
    [(BLUE, 0, -11.5, 6.5), (TEAL, -7.7, 4.5, 1.1), (HOME, 7.8, 4.4, 1.0),
     (GREY, 9.2, -1.4, 0.5), (TEAL, -9.3, -1.2, 0.7)],
    [(ORANGE, 0, -11.5, 6.5), (HOME, 8.6, 5.6, 0.7), (TEAL, -7.7, 4.4, 1.2),
     (GREY, 7.2, 3.6, 0.5), (PURPLE, -9.3, -1.4, 0.8)],
    [(PURPLE, 0, -11.5, 6.5), (TEAL, -7.6, 4.5, 1.0), (BLUE, 7.7, 4.3, 1.3),
     (GREY, 9.3, -1.3, 0.5), (HOME, -9.2, -1.4, 0.7)],
    [(TEAL, 0, -11.5, 6.5), (ORANGE, -7.7, 4.4, 1.1), (PURPLE, 7.6, 4.6, 1.2),
     (GREEN, 9.2, -1.2, 0.6), (BLUE, -9.4, -1.3, 0.8)],
    [(ORANGE, 0, -11.5, 6.5), (GREEN, -7.8, 4.3, 1.1), (BLUE, 7.7, 4.5, 1.0),
     (HOME, 9.3, -1.5, 0.6), (GREY, -9.2, -1.2, 0.7)],
    [(BLUE, 0, -11.5, 6.5), (ORANGE, -7.6, 4.4, 1.0), (GREEN, 7.8, 4.5, 1.2),
     (GREY, 9.2, -1.3, 0.5), (HOME, -9.3, -1.4, 0.7)],
]
assert len(SCENERY) == len(WORLDS)


def stop_spot(i):
    row, col = divmod(i, ROW)
    if row % 2:     # every other row runs right to left
        col = ROW - 1 - col
    return (col - (ROW - 1) / 2) * STEP_X, TOP - row * STEP_Y


def galaxy_map(s, rng):
    """The level select. A stop is a round button with its number and best
    stars; a line under the path names the stop under the pointer, or the
    next one to play. Dots show which page is up."""
    count = len(WORLDS)
    for k, (name, rgb, first, last) in enumerate(WORLDS):
        page = f"page-{k + 1}"
        s.add(page, f"Page {k + 1}", transform(0, 0, 0),
              brain=script("scripts/hud.decay", "MapPage", first=float(first), last=float(last)))
        # The world's own colour of space behind its page.
        space = WORLD_LEVELS[k][3]["space"]
        s.add(f"{page}-space", f"Page {k + 1} Space", transform(0, 0, -2.0, 60, 60), parent=page,
              look=shape("rect", space, layer=-1))
        for j, ((fill, stroke, style), x, y, r) in enumerate(SCENERY[k]):
            b = dict(x=x, y=y, r=r, fill=fill, stroke=stroke, style=style, sun=style == "sun")
            planet(s, rng, f"{page}-world-{j}", f"Page {k + 1} World {j}", b, [], None, parent=page)
        s.add(f"{page}-number", f"Page {k + 1} Number", transform(0, 0.53, 0), parent=page,
              classes=["world-number"],
              label=text(f"WORLD {k + 1}", 0.028, (1, 1, 1, 0.6), layer=121))
        s.add(f"{page}-name", f"Page {k + 1} Name", transform(0, 0.46, 0), parent=page,
              classes=["world-name"],
              label=text(name.upper(), 0.06, (*rgb, 1.0), layer=121))
        spots = [stop_spot(i) for i in range(last - first + 1)]
        for i in range(len(spots) - 1):
            (x0, y0), (x1, y1) = spots[i], spots[i + 1]
            w, h = max(abs(x1 - x0), 0.02), max(abs(y1 - y0), 0.02)
            s.add(f"{page}-path-{i}", f"Page {k + 1} Path {i}",
                  transform((x0 + x1) / 2, (y0 + y1) / 2, 0, w, h), parent=page, classes=["path"],
                  panel=ui_shape((0.55, 0.5, 0.85, 0.6), layer=104, radius=0.0))
        for n, (x, y) in zip(range(first, last + 1), spots):
            lid, lname = f"level-{n}", f"Level {n}"
            s.add(f"{lid}-here", f"{lname} Here", transform(x, y, 0, 0.15, 0.15), parent=page,
                  classes=["stop-here"],
                  panel=ui_shape((1.0, 0.86, 0.3, 0.95), layer=106, radius=0.5))
            s.add(lid, lname, transform(x, y, 0, 0.125, 0.125), parent=page, classes=["stop"],
                  panel=ui_shape((*[c * 0.3 for c in rgb], 1.0), layer=108, radius=0.5),
                  button={"sindri.ui.button": {"label": ""}})
            s.add(f"{lid}-number", f"{lname} Number", transform(x, y + 0.013, 0), parent=page,
                  classes=["stop-number"],
                  label=text(str(n - first + 1), 0.048, (*rgb, 1.0), layer=121))
            s.add(f"{lid}-stars", f"{lname} Stars", transform(x, y - 0.033, 0), parent=page,
                  classes=["stop-stars"],
                  label=text("", 0.022, (1.0, 0.86, 0.3), layer=121))
            s.add(f"{lid}-lock", f"{lname} Lock", transform(x, y, 0, 0.125, 0.125), parent=page,
                  classes=["stop-lock"],
                  panel=ui_shape((0.04, 0.03, 0.1, 0.72), layer=122, radius=0.5))
            s.add(f"{lid}-info", f"{lname} Info", transform(0, -0.33, 0), parent=page,
                  classes=["stop-info"],
                  label=text(f"{LEVELS[n - 1]['label']}  {LEVELS[n - 1]['title']}", 0.045,
                             (*rgb, 1.0), layer=121))
        dx = (k - (count - 1) / 2) * 0.05
        s.add(f"page-dot-{k + 1}", f"Page Dot {k + 1}", transform(dx, -0.47, 0, 0.022, 0.022),
              classes=["dot"],
              panel=ui_shape((1, 1, 1, 0.3), layer=110, radius=0.5))
        s.add(f"page-dot-{k + 1}-on", f"Page Dot {k + 1} On", transform(dx, -0.47, 0, 0.034, 0.034),
              classes=["dot-on"],
              panel=ui_shape((*rgb, 1.0), layer=111, radius=0.5))
    s.add("stop-detail", "Stop Detail", transform(0, -0.39, 0), classes=["stop-detail"],
          label=text("", 0.03, (1, 1, 1, 0.8), layer=121))
    s.button("back-page", "Back Page", -0.5, 0.05, 0.09, 0.14, "<", size=0.07,
             classes=["arrow", "back"])
    s.button("next-page", "Next Page", 0.5, 0.05, 0.09, 0.14, ">", size=0.07,
             classes=["arrow", "forward"])


def title_scene():
    rng = random.Random(1)
    s = Scene("Tiny Worlds")
    environment(s)
    s.add("camera", "Camera", transform(0, 0, 10.0),
          cam={"sindri.camera": {"projection": "orthographic", "vertical_size": 12.0,
                                 "near": 0.1, "far": 100.0, "fit": "shorter"}})
    sky(s, rng, -14, -10, 14, 10, 120)
    s.add("title-logic", "Title", logic=script("scripts/hud.decay", "Title"))
    s.add("title-text", "Title Text", transform(0, 0.78, 0), classes=["logo"],
          label=text("TINY WORLDS", 0.13, (1.0, 0.86, 0.3)))
    s.add("subtitle", "Subtitle", transform(0, 0.67, 0), classes=["tagline"],
          label=text("Launch Pip from world to world, all the way home", 0.036, (1, 1, 1, 0.9)))
    galaxy_map(s, rng)
    s.button("play-button", "Play Button", 0, -0.76, 0.4, 0.14, "PLAY", size=0.07,
             fill=(1.0, 0.86, 0.3, 0.35), classes=["primary", "play"])
    return s


def main():
    title_scene().write(ROOT / "title.scene")
    tests = ["# Written by tools/level.py: each level finished with every star.", ""]
    for level in sorted(LEVELS, key=lambda level: level["id"]):
        n = level["id"] - 1
        s, flights = level_scene(n, level)
        s.write(ROOT / f"level-{n + 1}.scene")
        tests.append(f'run "level {n + 1}: {level["title"]}" level-{n + 1}.scene \\')
        tests.append(f'    "{steps_for(level, flights)}"')
        print(f"level-{n + 1}.scene: {level['title']}, {len(s.entities)} entities")
    (ROOT / "tests" / "solutions.sh").write_text("\n".join(tests) + "\n")
    print("title.scene and tests/solutions.sh")


if __name__ == "__main__":
    main()
