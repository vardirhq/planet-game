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
from levels import LEVELS, rocks

ROOT = Path(__file__).resolve().parent.parent
FONT = "fonts/ChakraPetch-Bold.ttf"
HALF_HEIGHT = 0.45
DOTS = 40
# The solution's aim must sit this many frames inside its window, each side,
# and launching this many frames early or late must still get there.
MARGIN = 3


def linear(c):
    """Colours here are written as a paint program shows them; the engine blends in linear light."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def colour(rgb, a=1.0):
    return [round(linear(c), 4) for c in rgb[:3]] + [rgb[3] if len(rgb) == 4 else a]


def shade(rgb, k):
    return tuple(min(1.0, c * k) for c in rgb)


def quat_z(angle):
    return [0.0, 0.0, round(math.sin(angle / 2), 6), round(math.cos(angle / 2), 6)]


def transform(x, y, z=0.0, sx=1.0, sy=1.0, angle=0.0):
    return {"position": [round(x, 4), round(y, 4), z], "rotation": quat_z(angle),
            "scale": [round(sx, 4), round(sy, 4), 1.0]}


def shape(kind, fill, stroke=(0, 0, 0, 0), width=0.0, layer=0, **extra):
    data = {"kind": kind, "fill": colour(fill), "stroke": colour(stroke),
            "stroke_width": width, "layer": layer}
    data.update(extra)
    return {"sindri.shape": data}


def script(source, name, **properties):
    data = {"source": source, "script": name}
    if properties:
        data["properties"] = properties
    return {"sindri.script": data}


def text(content, size, rgba, layer=120, anchor="center"):
    return {"sindri.ui.text": {"text": content, "font": FONT, "font_size": size,
                               "line_height": round(size * 1.2, 4), "anchor": anchor,
                               "color": colour(rgba), "layer": layer}}


def ui_shape(rgba, layer=110, radius=0.25):
    return {"sindri.ui.shape": {"kind": "rect", "fill": colour(rgba), "layer": layer,
                                "corner_radius": radius, "anchor": "center"}}


class Scene:
    def __init__(self, name):
        self.name = name
        self.entities = []

    def add(self, id, name, tf=None, parent=None, tags=None, **components):
        entity = {"id": id, "name": name}
        if tf:
            entity["transform_3d"] = tf
        comps = {}
        for value in components.values():
            comps.update(value)
        if tags:
            comps["sindri.tags"] = {"tags": tags}
        entity["components"] = comps
        if parent:
            entity["parent"] = parent
        self.entities.append(entity)
        return id

    def button(self, id, name, x, y, w, h, label, size=0.06, fill=(1, 1, 1, 0.16)):
        self.add(id, name, transform(x, y, 0, w, h), panel=ui_shape(fill, radius=0.4),
                 button={"sindri.ui.button": {"label": ""}})
        self.add(f"{id}-label", f"{name} Label", transform(x, y, 0),
                 label=text(label, size, (1, 1, 1, 0.9), layer=121))

    def write(self, path):
        doc = {"format_version": 10, "metadata": {"name": self.name}, "entities": self.entities}
        path.write_text(json.dumps(doc, indent=1) + "\n")


def environment(s):
    s.add("environment", "Environment", env={"sindri.environment": {
        "background": colour((0.05, 0.04, 0.12)),
        "shadows": {"enabled": False, "map_size": 1024, "distance": 32.0, "bias": 0.002},
    }})


def sky(s, rng, x0, y0, x1, y1, count):
    for i in range(count):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        size = rng.choice([0.06, 0.08, 0.1, 0.14])
        glow = rng.uniform(0.45, 1.0)
        s.add(f"sky-{i}", "Sky Star", transform(x, y, -1.0, size, size),
              look=shape("ellipse", (glow, glow, min(1.0, glow + 0.1)), layer=0))


def star_points():
    pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        d = 0.5 if k % 2 == 0 else 0.22
        pts.append([round(math.cos(a) * d, 4), round(math.sin(a) * d, 4)])
    return pts


def star(s, id, x, y):
    s.add(id, "Star", transform(x, y, 0.0, 0.62, 0.62), tags=["star"],
          look=shape("polygon", (1.0, 0.86, 0.25), (1.0, 0.98, 0.75), 0.08,
                     layer=6, points=star_points()),
          spin=script("scripts/world.decay", "Spinner"))


def planet(s, rng, pid, name, b, tags, body_script):
    """A planet, with its air, spots and grass as children so a moon carries them."""
    x, y = flight.body_pos(b, 0.0)
    r, fill, stroke = b["r"], b["fill"], b["stroke"]
    parts = {"look": shape("ellipse", fill, stroke, 0.05, layer=2)}
    if body_script:
        parts["body"] = body_script
    s.add(pid, name, transform(x, y, 0.0, 2 * r, 2 * r), tags=tags, **parts)
    # Children are measured in the planet's own unit circle.
    if b.get("sun"):
        k = 1 + 2.4 / (2 * r)
        s.add(f"{pid}-glow", f"{name} Glow", transform(0, 0, 0.0, k, k), parent=pid,
              look=shape("ellipse", (1.0, 0.7, 0.2, 0.18), layer=1, blend="add"))
    else:
        k = 1 + 2.2 / (2 * r)
        s.add(f"{pid}-air", f"{name} Air", transform(0, 0, 0.0, k, k), parent=pid,
              look=shape("ellipse", (*fill, 0.10), layer=1))
    for j in range(4):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0.05, 0.28)
        k = rng.uniform(0.10, 0.22)
        spot = (1.0, 0.95, 0.6) if b.get("sun") else shade(fill, 0.82)
        s.add(f"{pid}-spot-{j}", f"{name} Spot",
              transform(math.cos(a) * d, math.sin(a) * d, 0.0, k, k * rng.uniform(0.8, 1.0)),
              parent=pid, look=shape("ellipse", spot, layer=3))
    if b.get("sun"):
        return
    tufts = max(5, int(r * 5))
    for j in range(tufts):
        a = j / tufts * math.tau + rng.uniform(-0.1, 0.1)
        rr = 0.5 + 0.05 / (2 * r)
        s.add(f"{pid}-tuft-{j}", f"{name} Tuft",
              transform(math.cos(a) * rr, math.sin(a) * rr, 0.0, 0.18 / (2 * r), 0.2 / (2 * r),
                        a - math.pi / 2),
              parent=pid, look=shape("polygon", shade(fill, 1.25), layer=3, count=3.0))


def on_surface(b, degrees, height, t=0.0):
    x, y = flight.body_pos(b, t)
    a = math.radians(degrees)
    return (x + math.cos(a) * (b["r"] + height), y + math.sin(a) * (b["r"] + height)), a - math.pi / 2


def bounds(level):
    xs, ys = [], []
    for b in level["bodies"]:
        if b.get("orbit"):
            ox, oy, rad, *_ = b["orbit"]
            xs += [ox - rad - b["r"], ox + rad + b["r"]]
            ys += [oy - rad - b["r"], oy + rad + b["r"]]
        else:
            xs += [b["x"] - b["r"], b["x"] + b["r"]]
            ys += [b["y"] - b["r"], b["y"] + b["r"]]
    for b in level.get("belts", []):
        reach = b["radius"] + b["size"]
        xs += [b["x"] - reach, b["x"] + reach]
        ys += [b["y"] - reach, b["y"] + reach]
    return min(xs), min(ys), max(xs), max(ys)


def launches(level):
    """The solution's launches as (launcher index, aim frames, time, power frames)."""
    return [tuple(s) + (0,) * (4 - len(s)) for s in level["solution"]]


def adjustable(launcher):
    return launcher.get("max_power", 0.0) > launcher.get("min_power", 0.0)


def window(level, launcher, frames, t0, push=0):
    """The run of aims either side of `frames` that end the same way it does."""
    bodies = level["bodies"]
    b = bodies[launcher["body"]]

    def outcome(f, t=t0, p=push):
        power = flight.power_after(launcher, p)
        start = flight.launch_state(b, launcher["deg"], flight.aim_after(f, launcher), power, t)
        o, i, _, path, secs = flight.fly(bodies, start, [], bounds(level), t, launcher["body"],
                                         rocks(level))
        return (o, i), path, secs

    want, path, secs = outcome(frames)
    for late in range(-MARGIN, MARGIN + 1):
        got = outcome(frames, t0 + late * flight.STEP)[0]
        assert got == want, f"launching {late} frames off at {t0}s ends {got}, not {want}"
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
    return want, path, secs, lo, hi


def solve(n, level):
    """Flies the solution; returns the space stars' positions and each flight."""
    bodies = level["bodies"]
    for l in level["launchers"]:
        assert not bodies[l["body"]].get("orbit"), "launchers stand on still planets"
    flights = []
    plan = launches(level)
    for k, (li, frames, t0, push) in enumerate(plan):
        launcher = level["launchers"][li]
        last = k == len(plan) - 1
        target = level["home"] if last else level["launchers"][plan[k + 1][0]]["body"]
        if push:
            assert adjustable(launcher), f"level {n + 1}: launcher {li} has a fixed power"
            p = flight.power_after(launcher, push)
            assert launcher["min_power"] < p < launcher["max_power"], \
                f"level {n + 1}: power {p} is at an end of its range"
        assert launcher.get("turns", True) or frames == 0, f"level {n + 1}: launcher {li} cannot turn"
        want, path, secs, lo, hi = window(level, launcher, frames, t0, push)
        name = f"level {n + 1} launch {k + 1}"
        assert want == ("land", target), f"{name} ends {want}, not on body {target}"
        assert frames - lo >= MARGIN and hi - frames >= MARGIN, \
            f"{name}: aim {frames} is too near the edge of {lo}..{hi}"
        flights.append((path, secs))
    stars = []
    for k, fraction in level["space_stars"]:
        path, _ = flights[k]
        stars.append(path[int(len(path) * fraction)])
    for i, (x, y) in enumerate(stars):
        for b in bodies:
            if b.get("orbit"):
                continue  # a moon sweeps past stars; only still planets could hide one
            bx, by = flight.body_pos(b, 0.0)
            assert math.hypot(x - bx, y - by) > b["r"] + 0.8, f"level {n + 1}: star {i} in a planet"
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

    for k, (li, frames, t0, push) in enumerate(launches(level)):
        launcher = level["launchers"][li]
        for body_index, deg in [w for w in walk_stars if w[0] == launcher["body"]]:
            (x, y), _ = on_surface(bodies[body_index], deg, 0.6)
            go(f"place:hero={x:.3f},{y:.3f}", 1 / 60)
            go("wait:0.4", 0.4)
            walk_stars.remove((body_index, deg))
        (x, y), _ = on_surface(bodies[launcher["body"]], launcher["deg"], HALF_HEIGHT)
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
        assert clock <= t0 + 1e-6, f"launch {k + 1} is due at {t0}s, but boarding takes until {clock:.2f}s"
        if clock < t0:
            go(f"wait:{t0 - clock:.3f}", t0 - clock)
        go("key:Space", 1 / 60)
        go(f"wait:{flights[k][1] + 0.6:.2f}", flights[k][1] + 0.6)
    assert not walk_stars, "a walk star is on a planet the solution never stands on"
    total = len(level["walk_stars"]) + len(level["space_stars"])
    steps += ["expect:won=1", f"expect:stars={total}", "wait:1.5", "shot"]
    return " ".join(steps)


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


def asteroids(s, rng, level):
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
                           orbit_y=float(oy), orbit_radius=float(radius),
                           orbit_speed=float(speed), orbit_phase=round(phase, 6),
                           tumble=round(rng.uniform(-1.2, 1.2), 3)))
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
    s.add("hero-pack", "Hero Pack", transform(-0.26, 0.0, 0, 0.22, 0.5), parent=look,
          look=shape("rect", (0.55, 0.6, 0.75), (0.12, 0.12, 0.2), 0.1,
                     layer=11, corner_radius=0.3))
    s.add("hero-body", "Hero Body", transform(0, -0.08, 0, 0.5, 0.62), parent=look,
          look=shape("rect", (0.97, 0.97, 1.0), (0.12, 0.12, 0.2), 0.08,
                     layer=12, corner_radius=0.45))
    s.add("hero-visor", "Hero Visor", transform(0.1, 0.07, 0, 0.32, 0.22), parent=look,
          look=shape("ellipse", (0.2, 0.75, 0.95), (0.12, 0.12, 0.2), 0.12, layer=13))
    s.add("hero-antenna", "Hero Antenna", transform(-0.1, 0.36, 0, 0.12, 0.12), parent=look,
          look=shape("ellipse", (1.0, 0.4, 0.5), layer=13))


def hud(s, n, level):
    s.add("hud", "Hud", hud=script("scripts/hud.decay", "Hud", level=float(n + 1),
                                    title=level["title"], hint=level["hint"]))
    s.add("top-panel", "Top Panel", transform(0, 0.855, 0, 0.7, 0.21),
          panel=ui_shape((0.05, 0.04, 0.14, 0.75), radius=0.25))
    s.add("level-title", "Level Title", transform(0, 0.91, 0),
          label=text("", 0.05, (1.0, 1.0, 1.0)))
    s.add("star-count", "Star Count", transform(-0.15, 0.8, 0),
          label=text("STARS {}/{}", 0.045, (1.0, 0.86, 0.3)))
    s.add("rocket-count", "Rocket Count", transform(0.16, 0.8, 0),
          label=text("ROCKETS {}", 0.045, (0.7, 0.95, 0.9)))
    s.add("message", "Message", transform(0, 0.62, 0),
          label=text("", 0.042, (1.0, 1.0, 1.0)))
    s.add("debug-label", "Debug Label", transform(0, 0.55, 0),
          label=text("", 0.028, (0.6, 0.65, 0.75)))
    s.button("menu-button", "Menu Button", -0.46, 0.9, 0.14, 0.1, "MENU", size=0.035)
    s.button("restart-button", "Restart Button", 0.46, 0.9, 0.14, 0.1, "R", size=0.05)
    s.button("left-button", "Left Button", -0.42, -0.82, 0.2, 0.2, "<", size=0.07)
    s.button("right-button", "Right Button", -0.16, -0.82, 0.2, 0.2, ">", size=0.07)
    s.button("jump-button", "Jump Button", 0.32, -0.82, 0.36, 0.2, "JUMP", size=0.06)
    s.button("out-button", "Out Button", 0.32, -0.6, 0.2, 0.1, "OUT", size=0.04)
    # Shown on adjustable launchers only.
    s.button("less-button", "Less Button", -0.42, -0.6, 0.2, 0.1, "-", size=0.06)
    s.button("more-button", "More Button", -0.16, -0.6, 0.2, 0.1, "+", size=0.06)
    s.add("power-label", "Power Label", transform(-0.29, -0.49, 0),
          label=text("POWER {}%", 0.04, (1.0, 0.75, 0.4)))

    s.add("done-panel", "Done Panel", transform(0, 0, 0))
    s.add("done-back", "Done Back", transform(0, 0.13, 0, 1.1, 0.5), parent="done-panel",
          panel=ui_shape((0.05, 0.04, 0.14, 0.9), layer=130, radius=0.12))
    s.add("done-title", "Done Title", transform(0, 0.3, 0), parent="done-panel",
          label=text("HOME!", 0.06, (1.0, 0.86, 0.3), layer=131))
    s.add("done-detail", "Done Detail", transform(0, 0.17, 0), parent="done-panel",
          label=text("", 0.045, (1.0, 1.0, 1.0), layer=131))
    for id, name, x, label in [("retry-button", "Retry Button", -0.2, "RETRY"),
                               ("next-button", "Next Button", 0.2, "NEXT")]:
        s.add(id, name, transform(x, -0.02, 0, 0.32, 0.12), parent="done-panel",
              panel=ui_shape((1.0, 1.0, 1.0, 0.18), layer=132, radius=0.4),
              button={"sindri.ui.button": {"label": ""}})
        s.add(f"{id}-label", f"{name} Label", transform(x, -0.02, 0), parent="done-panel",
              label=text(label, 0.05, (1.0, 1.0, 1.0), layer=133))


def level_scene(n, level):
    rng = random.Random(100 + n)
    s = Scene(f"{n + 1}  {level['title']}")
    bodies = level["bodies"]
    min_x, min_y, max_x, max_y = bounds(level)
    environment(s)
    s.add("camera", "Camera", transform((min_x + max_x) / 2, (min_y + max_y) / 2, 10.0),
          cam={"sindri.camera": {"projection": "orthographic", "vertical_size": 20.0,
                                 "near": 0.1, "far": 100.0, "fit": "shorter"}},
          # Shake only: Follow moves, turns and zooms the camera itself.
          shake={"sindri.camera.behavior": {"shake": {"strength": 0.25, "frequency": 40.0,
                                                      "decay": 2.5}}},
          follow=script("scripts/world.decay", "Follow",
                        overview_x=round((min_x + max_x) / 2, 3),
                        overview_y=round((min_y + max_y) / 2, 3),
                        # Tall levels leave room above and below for the interface.
                        overview_size=round(max(max_x - min_x + 3.0,
                                                (max_y - min_y) * 1.3 + 2.0), 3)))
    sky(s, rng, min_x - 16, min_y - 16, max_x + 16, max_y + 16, 220)

    for i, b in enumerate(bodies):
        pid = f"planet-{i}"
        home = i == level["home"]
        name = "Home" if home else ("Sun" if b.get("sun") else f"Planet {i}")
        props = dict(density=b.get("density", 1.0), sun=bool(b.get("sun")), home=home)
        if b.get("orbit"):
            ox, oy, rad, speed, phase = b["orbit"]
            props.update(orbit_x=ox, orbit_y=oy, orbit_radius=rad, orbit_speed=speed,
                         orbit_phase=phase)
        planet(s, rng, pid, name, b, ["planet"], script("scripts/game.decay", "Body", **props))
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
                           preview=l["preview"], deg=float(l["deg"]),
                           rocket_name=f"Launcher {i} Rocket", arrow_name=f"Launcher {i} Arrow"))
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

    asteroids(s, rng, level)
    stars, flights = solve(n, level)
    for i, (body_index, deg) in enumerate(level["walk_stars"]):
        (x, y), _ = on_surface(bodies[body_index], deg, 0.6)
        star(s, f"star-walk-{i}", x, y)
    for i, (x, y) in enumerate(stars):
        star(s, f"star-space-{i}", x, y)

    for i in range(DOTS):
        s.add(f"dot-{i}", "Dot", transform(0, 0, 0.5, 0.16, 0.16), tags=["dot"],
              look=shape("ellipse", (1.0, 1.0, 1.0, 0.85), layer=7))

    ship = s.add("ship", "Ship", transform(0, 0, 0.4))
    s.add("ship-flame", "Ship Flame", transform(0, -0.75, 0, 0.35, 0.6), parent=ship,
          look=shape("ellipse", (1.0, 0.62, 0.15), (1.0, 0.92, 0.4), 0.12, layer=8))
    rocket_look(s, ship, ship, 0.75, lift=0.0)

    hero(s, bodies[level["start"][0]], level["start"][1], level)
    hud(s, n, level)
    return s, flights


def title_scene():
    rng = random.Random(1)
    s = Scene("Tiny Worlds")
    environment(s)
    s.add("camera", "Camera", transform(0, 0, 10.0),
          cam={"sindri.camera": {"projection": "orthographic", "vertical_size": 12.0,
                                 "near": 0.1, "far": 100.0, "fit": "shorter"}})
    sky(s, rng, -14, -10, 14, 10, 120)
    planet(s, rng, "title-planet", "Title Planet",
           dict(x=0, y=-11.5, r=6.5, fill=(0.36, 0.78, 0.42), stroke=(0.16, 0.42, 0.22)), [], None)
    planet(s, rng, "title-moon", "Title Moon",
           dict(x=7.5, y=4.5, r=1.2, fill=(0.95, 0.36, 0.42), stroke=(0.52, 0.14, 0.20)), [], None)
    s.add("title-logic", "Title", logic=script("scripts/hud.decay", "Title"))
    s.add("title-text", "Title Text", transform(0, 0.66, 0),
          label=text("TINY WORLDS", 0.13, (1.0, 0.86, 0.3)))
    s.add("subtitle", "Subtitle", transform(0, 0.5, 0),
          label=text("Launch Pip from world to world, all the way home", 0.036, (1, 1, 1, 0.9)))
    for i, level in enumerate(LEVELS):
        col, row = i % 3, i // 3
        x, y = (col - 1) * 0.36, 0.3 - row * 0.25
        name = f"Level {i + 1}"
        s.add(f"level-{i + 1}", name, transform(x, y, 0, 0.33, 0.22),
              panel=ui_shape((0.2, 0.17, 0.4, 0.85), radius=0.15),
              button={"sindri.ui.button": {"label": ""}})
        s.add(f"level-{i + 1}-number", f"{name} Number", transform(x, y + 0.055, 0),
              label=text(str(i + 1), 0.07, (1.0, 0.86, 0.3), layer=121))
        s.add(f"level-{i + 1}-name", f"{name} Name", transform(x, y - 0.025, 0),
              label=text(level["title"], 0.032, (1, 1, 1), layer=121))
        s.add(f"level-{i + 1}-stars", f"{name} Stars", transform(x, y - 0.07, 0),
              label=text("new", 0.032, (0.7, 0.95, 0.9), layer=121))
    s.button("play-button", "Play Button", 0, -0.72, 0.4, 0.14, "PLAY", size=0.07,
             fill=(1.0, 0.86, 0.3, 0.35))
    return s


def main():
    title_scene().write(ROOT / "title.scene")
    tests = ["# Written by tools/level.py: each level finished with every star.", ""]
    for n, level in enumerate(LEVELS):
        s, flights = level_scene(n, level)
        s.write(ROOT / f"level-{n + 1}.scene")
        tests.append(f'run "level {n + 1}: {level["title"]}" level-{n + 1}.scene \\')
        tests.append(f'    "{steps_for(level, flights)}"')
        print(f"level-{n + 1}.scene: {level['title']}, {len(s.entities)} entities")
    (ROOT / "tests" / "solutions.sh").write_text("\n".join(tests) + "\n")
    print("title.scene and tests/solutions.sh")


if __name__ == "__main__":
    main()
