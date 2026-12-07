#!/usr/bin/env python3
"""Writes main.scene: the planets, what sits on them, Pip, the rocket and the HUD.

Edit the numbers here and run `python3 tools/level.py` rather than editing the
scene by hand. Positions on a planet are given as an angle in degrees
(0 is the planet's right, 90 its top) and a height above its surface.
"""

import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONT = "fonts/ChakraPetch-Bold.ttf"

# Pip stands half_height above a surface and jumps this high with
# Hero.jump_speed under Hero.gravity; a launch pad sends Pip much higher.
HALF_HEIGHT = 0.45
JUMP_HEIGHT = 9.5**2 / (2 * 20.0)
PAD_HEIGHT = (9.5 + 15.5) ** 2 / (2 * 20.0)
FIELD = 4.5

# name: (x, y, radius, fill, stroke)
PLANETS = {
    "Meadow": (0.0, 0.0, 3.0, (0.36, 0.78, 0.42), (0.16, 0.42, 0.22)),
    "Ember": (7.5, 2.0, 1.8, (0.98, 0.58, 0.26), (0.58, 0.26, 0.10)),
    "Grape": (13.5, -1.5, 2.4, (0.66, 0.42, 0.92), (0.34, 0.18, 0.52)),
    "Pebble": (13.0, -8.6, 1.5, (0.48, 0.72, 0.98), (0.20, 0.36, 0.62)),
    "Harbour": (22.0, 3.0, 3.2, (0.95, 0.36, 0.42), (0.52, 0.14, 0.20)),
}

# Which hops must be possible, and how: by an ordinary jump or from a pad.
HOPS = [
    ("Meadow", "Ember", "jump"),
    ("Ember", "Grape", "jump"),
    ("Grape", "Pebble", "jump"),
    ("Grape", "Harbour", "pad"),
]

STARS = [  # planet, angle, height above the surface
    ("Meadow", 150, 0.6),
    ("Ember", 90, 1.9),
    ("Ember", 250, 0.6),
    ("Grape", 300, 0.6),
    ("Pebble", 200, 0.6),
    ("Pebble", 0, 1.8),
    ("Harbour", 200, 1.6),
]
SPIKES = [  # planet, angle
    ("Ember", 320),
    ("Grape", 60),
    ("Harbour", 125),
    ("Harbour", 138),
    ("Harbour", 151),
]
PADS = [("Grape", 15)]
ROCKET = ("Harbour", 80)
START = ("Meadow", 90)


def linear(c):
    """Colours here are written as a paint program shows them; the engine blends in linear light."""
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def colour(rgb, a=1.0):
    return [round(linear(c), 4) for c in rgb] + [a]


def shade(rgb, k):
    return tuple(min(1.0, c * k) for c in rgb)


def on_surface(planet, degrees, height):
    x, y, r, *_ = PLANETS[planet]
    a = math.radians(degrees)
    return (x + math.cos(a) * (r + height), y + math.sin(a) * (r + height)), a - math.pi / 2


def quat_z(angle):
    return [0.0, 0.0, round(math.sin(angle / 2), 6), round(math.cos(angle / 2), 6)]


def transform(x, y, z=0.0, sx=1.0, sy=1.0, angle=0.0):
    return {
        "position": [round(x, 4), round(y, 4), z],
        "rotation": quat_z(angle),
        "scale": [round(sx, 4), round(sy, 4), 1.0],
    }


def shape(kind, fill, stroke=(0, 0, 0, 0), width=0.0, layer=0, **extra):
    data = {
        "kind": kind,
        "fill": colour(fill[:3], fill[3]) if len(fill) == 4 else colour(fill),
        "stroke": colour(stroke[:3], stroke[3]) if len(stroke) == 4 else colour(stroke),
        "stroke_width": width,
        "layer": layer,
    }
    data.update(extra)
    return {"sindri.shape": data}


class Scene:
    def __init__(self):
        self.entities = []

    def add(self, id, name, tf=None, parent=None, disabled=False, tags=None, **components):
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
        if disabled:
            entity["disabled"] = True
        self.entities.append(entity)
        return id


def script(source, name, **properties):
    data = {"source": source, "script": name}
    if properties:
        data["properties"] = properties
    return {"sindri.script": data}


def check_hops():
    """A hop works when, at the top of its jump, Pip is nearer the next surface."""
    for a, b, how in HOPS:
        ax, ay, ar, *_ = PLANETS[a]
        bx, by, br, *_ = PLANETS[b]
        gap = math.hypot(bx - ax, by - ay) - ar - br
        reach = JUMP_HEIGHT if how == "jump" else PAD_HEIGHT
        # Pip's centre crosses the midpoint between the two surfaces.
        needed = gap / 2 + HALF_HEIGHT
        assert needed < reach, f"{a} to {b}: gap {gap:.2f} needs {needed:.2f}, reach {reach:.2f}"
        assert gap < 2 * FIELD, f"{a} to {b}: gap {gap:.2f} leaves a hole in gravity"
        if how == "pad":
            assert needed > JUMP_HEIGHT, f"{a} to {b} is jumpable; it needs no pad"


def build():
    check_hops()
    s = Scene()
    rng = random.Random(7)

    s.add("environment", "Environment", **{"env": {"sindri.environment": {
        "background": colour((0.05, 0.04, 0.12)),
        "shadows": {"enabled": False, "map_size": 1024, "distance": 32.0, "bias": 0.002},
    }}})
    sx, sy = on_surface(*START, HALF_HEIGHT)[0]
    s.add("camera", "Camera", transform(sx, sy, 10.0),
          cam={"sindri.camera": {"projection": "orthographic", "vertical_size": 15.0,
                                 "near": 0.1, "far": 100.0, "fit": "shorter"}},
          # Shake only: Follow, below, moves and turns the camera itself.
          shake={"sindri.camera.behavior": {"shake": {"strength": 0.25, "frequency": 40.0,
                                                      "decay": 2.5}}},
          follow=script("scripts/world.decay", "Follow"))

    # A sky of far stars, wider than anywhere the camera goes.
    for i in range(170):
        x, y = rng.uniform(-22, 44), rng.uniform(-28, 24)
        size = rng.choice([0.06, 0.08, 0.1, 0.14])
        glow = rng.uniform(0.45, 1.0)
        s.add(f"sky-{i}", "Sky Star", transform(x, y, -1.0, size, size),
              look=shape("ellipse", (glow, glow, min(1.0, glow + 0.1), 1.0), layer=0))

    for name, (x, y, r, fill, stroke) in PLANETS.items():
        pid = name.lower()
        s.add(f"{pid}-air", f"{name} Air", transform(x, y, 0.0, 2 * (r + 1.1), 2 * (r + 1.1)),
              look=shape("ellipse", (*fill, 0.10), layer=1))
        s.add(pid, name, transform(x, y, 0.0, 2 * r, 2 * r), tags=["planet"],
              look=shape("ellipse", fill, stroke, 0.05, layer=2))
        # Craters and patches, in the planet's own unit circle.
        for j in range(4):
            a = rng.uniform(0, math.tau)
            d = rng.uniform(0.05, 0.28)
            k = rng.uniform(0.10, 0.22)
            s.add(f"{pid}-spot-{j}", f"{name} Spot",
                  transform(math.cos(a) * d, math.sin(a) * d, 0.0, k, k * rng.uniform(0.8, 1.0)),
                  parent=pid, look=shape("ellipse", shade(fill, 0.82), layer=3))
        # Grass tufts around the rim.
        for j in range(int(r * 5)):
            a = j / int(r * 5) * 360 + rng.uniform(-6, 6)
            (tx, ty), turn = on_surface(name, a, 0.05)
            s.add(f"{pid}-tuft-{j}", f"{name} Tuft", transform(tx, ty, 0.0, 0.18, 0.2, turn),
                  look=shape("polygon", shade(fill, 1.25), layer=3, count=3.0))

    for i, (planet, deg, h) in enumerate(STARS):
        (x, y), _ = on_surface(planet, deg, h)
        s.add(f"star-{i}", "Star", transform(x, y, 0.0, 0.62, 0.62), tags=["star"],
              look=shape("polygon", (1.0, 0.86, 0.25, 1.0), (1.0, 0.98, 0.75, 1.0), 0.08,
                         layer=5, count=5.0, points=star_points()),
              spin=script("scripts/world.decay", "Spinner"))

    for i, (planet, deg) in enumerate(SPIKES):
        (x, y), turn = on_surface(planet, deg, 0.22)
        s.add(f"spike-{i}", "Spikes", transform(x, y, 0.0, 0.8, 0.5, turn), tags=["hazard"],
              look=shape("polygon", (0.92, 0.95, 1.0, 1.0), (0.45, 0.1, 0.2, 1.0), 0.08,
                         layer=4, points=[[-0.5, -0.5], [-0.33, 0.5], [-0.16, -0.5],
                                          [0.0, 0.5], [0.16, -0.5], [0.33, 0.5], [0.5, -0.5]]))

    for i, (planet, deg) in enumerate(PADS):
        (x, y), turn = on_surface(planet, deg, 0.1)
        pad = s.add(f"pad-{i}", "Launch Pad", transform(x, y, 0.0, 1.0, 1.0, turn), tags=["pad"])
        s.add(f"pad-{i}-base", "Pad Base", transform(0, 0, 0, 1.0, 0.2), parent=pad,
              look=shape("rect", (0.25, 0.95, 0.85, 1.0), (0.05, 0.35, 0.35, 1.0), 0.08,
                         layer=4, corner_radius=0.3))
        s.add(f"pad-{i}-arrow", "Pad Arrow", transform(0, 0.42, 0, 0.42, 0.42), parent=pad,
              look=shape("polygon", (0.25, 0.95, 0.85, 0.75), layer=4, count=3.0))

    (rx, ry), turn = on_surface(*ROCKET, 0.95)
    rocket = s.add("rocket", "Rocket", transform(rx, ry, 0.0, 1.0, 1.0, turn), tags=["rocket"],
                   fly=script("scripts/world.decay", "Rocket"))
    s.add("rocket-flame", "Rocket Flame", transform(0, -1.05, 0, 0.45, 0.8), parent=rocket,
          look=shape("ellipse", (1.0, 0.62, 0.15, 1.0), (1.0, 0.92, 0.4, 1.0), 0.12, layer=4))
    s.add("rocket-fins", "Rocket Fins", transform(0, -0.6, 0, 1.2, 0.6), parent=rocket,
          look=shape("polygon", (0.85, 0.2, 0.3, 1.0), (0.3, 0.05, 0.1, 1.0), 0.06,
                     layer=5, count=3.0))
    s.add("rocket-body", "Rocket Body", transform(0, 0, 0, 0.7, 1.6), parent=rocket,
          look=shape("ellipse", (0.94, 0.94, 0.98, 1.0), (0.3, 0.32, 0.45, 1.0), 0.06, layer=6))
    s.add("rocket-window", "Rocket Window", transform(0, 0.25, 0, 0.32, 0.32), parent=rocket,
          look=shape("ellipse", (0.35, 0.8, 1.0, 1.0), (0.3, 0.32, 0.45, 1.0), 0.15, layer=7))

    (hx, hy), turn = on_surface(*START, HALF_HEIGHT)
    hero = s.add("hero", "Hero", transform(hx, hy, 0.0, 1.0, 1.0, turn),
                 brain=script("scripts/hero.decay", "Hero"))
    look = s.add("hero-look", "Hero Look", transform(0, 0, 0), parent=hero)
    s.add("hero-pack", "Hero Pack", transform(-0.26, 0.0, 0, 0.22, 0.5), parent=look,
          look=shape("rect", (0.55, 0.6, 0.75, 1.0), (0.12, 0.12, 0.2, 1.0), 0.1,
                     layer=8, corner_radius=0.3))
    s.add("hero-body", "Hero Body", transform(0, -0.08, 0, 0.5, 0.62), parent=look,
          look=shape("rect", (0.97, 0.97, 1.0, 1.0), (0.12, 0.12, 0.2, 1.0), 0.08,
                     layer=9, corner_radius=0.45))
    s.add("hero-visor", "Hero Visor", transform(0.1, 0.07, 0, 0.32, 0.22), parent=look,
          look=shape("ellipse", (0.2, 0.75, 0.95, 1.0), (0.12, 0.12, 0.2, 1.0), 0.12, layer=10))
    s.add("hero-antenna", "Hero Antenna", transform(-0.1, 0.36, 0, 0.12, 0.12), parent=look,
          look=shape("ellipse", (1.0, 0.4, 0.5, 1.0), layer=10))

    hud(s)
    return {"format_version": 10, "metadata": {"name": "Tiny Worlds"}, "entities": s.entities}


def star_points():
    pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        d = 0.5 if k % 2 == 0 else 0.22
        pts.append([round(math.cos(a) * d, 4), round(math.sin(a) * d, 4)])
    return pts


def text(content, size, colour_, layer=120, anchor="center"):
    return {"sindri.ui.text": {"text": content, "font": FONT, "font_size": size,
                               "line_height": round(size * 1.2, 4), "anchor": anchor,
                               "color": colour(colour_[:3], colour_[3]), "layer": layer}}


def ui_shape(fill, layer=110, radius=0.25):
    return {"sindri.ui.shape": {"kind": "rect", "fill": colour(fill[:3], fill[3]), "layer": layer,
                                "corner_radius": radius, "anchor": "center"}}


def hud(s):
    s.add("hud", "Hud", hud=script("scripts/hud.decay", "Hud"))
    s.add("score-panel", "Score Panel", transform(0, 0.88, 0, 0.62, 0.13),
          panel=ui_shape([0.05, 0.04, 0.14, 0.9], radius=0.4))
    s.add("star-count", "Star Count", transform(-0.12, 0.88, 0),
          label=text("STARS {}/{}", 0.055, [1.0, 0.86, 0.3, 1.0]))
    s.add("clock", "Clock", transform(0.17, 0.88, 0),
          label=text("0.0s", 0.055, [0.85, 0.9, 1.0, 1.0]))
    s.add("message", "Message", transform(0, 0.66, 0),
          label=text("", 0.05, [1.0, 1.0, 1.0, 1.0]))

    # Touch controls; a mouse can press them too.
    for id, name, x, label in [("left-button", "Left Button", -0.42, "<"),
                               ("right-button", "Right Button", -0.16, ">"),
                               ("jump-button", "Jump Button", 0.32, "JUMP")]:
        width = 0.36 if label == "JUMP" else 0.2
        s.add(id, name, transform(x, -0.82, 0, width, 0.2),
              panel=ui_shape([1.0, 1.0, 1.0, 0.14], radius=0.4),
              button={"sindri.ui.button": {"label": ""}})
        s.add(f"{id}-label", f"{name} Label", transform(x, -0.82, 0),
              label=text(label, 0.07, [1.0, 1.0, 1.0, 0.8], layer=121))

    # Shown once the rocket is away: a holder at the overlay's centre.
    s.add("win-banner", "Win Banner", transform(0, 0, 0))
    s.add("win-panel", "Win Panel", transform(0, 0.25, 0, 1.0, 0.42), parent="win-banner",
          panel=ui_shape([0.05, 0.04, 0.14, 0.85], radius=0.15))
    s.add("win-title", "Win Title", transform(0, 0.32, 0), parent="win-banner",
          label=text("LIFT-OFF!", 0.11, [1.0, 0.86, 0.3, 1.0], layer=121))
    s.add("win-detail", "Win Detail", transform(0, 0.17, 0), parent="win-banner",
          label=text("", 0.04, [1.0, 1.0, 1.0, 1.0], layer=121))
    s.add("restart-button", "Restart Button", transform(0.45, 0.88, 0, 0.12, 0.12),
          panel=ui_shape([1.0, 1.0, 1.0, 0.14], radius=0.4),
          button={"sindri.ui.button": {"label": ""}})
    s.add("restart-label", "Restart Label", transform(0.45, 0.88, 0),
          label=text("R", 0.055, [1.0, 1.0, 1.0, 0.8], layer=121))


if __name__ == "__main__":
    scene = build()
    out = ROOT / "main.scene"
    out.write_text(json.dumps(scene, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(scene['entities'])} entities")
