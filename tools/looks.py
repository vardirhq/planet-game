"""How each kind of planet is drawn: its surface, its features and its air.

A planet's `style` (from its look in levels.py) picks one of the painters
here. Everything is a child of the planet, measured in its own unit circle
(radius 0.5), so a moon carries its features round and a spinning world turns
them. Sizes meant in world units are divided by the planet's diameter.
Only the look changes; the flight and the walking see a plain circle.
"""

import math

from scene import script, shade, shape, transform


def blob(rng, radius, lumps=9, wobble=0.25):
    """An irregular outline round the origin: a continent, an island, a cloud."""
    pts = []
    for k in range(lumps):
        a = k / lumps * math.tau
        d = radius * rng.uniform(1.0 - wobble, 1.0 + wobble)
        pts.append([round(math.cos(a) * d, 4), round(math.sin(a) * d, 4)])
    return pts


class Painter:
    def __init__(self, s, rng, pid, name, b):
        self.s, self.rng, self.pid, self.name, self.b = s, rng, pid, name, b
        self.d = 2 * b["r"]
        self.n = 0

    def add(self, part, tf, look, **more):
        self.n += 1
        if look is not None:
            more["look"] = look
        return self.s.add(f"{self.pid}-{part.lower().replace(' ', '-')}-{self.n}",
                          f"{self.name} {part}", tf, parent=self.pid, **more)

    def inside(self, reach=0.36):
        """A random point well inside the disk."""
        a = self.rng.uniform(0, math.tau)
        d = math.sqrt(self.rng.uniform(0, 1)) * reach
        return math.cos(a) * d, math.sin(a) * d

    def around(self, count, jitter=0.12):
        """Angles spread round the surface, a little uneven."""
        return [j / count * math.tau + self.rng.uniform(-jitter, jitter) for j in range(count)]

    def standing(self, a, w, h, lift=0.0):
        """A transform for something `w` by `h` world units standing on the surface at `a`."""
        rr = 0.5 + (h * 0.5 + lift) / self.d
        return transform(math.cos(a) * rr, math.sin(a) * rr, 0.0, w / self.d, h / self.d,
                         a - math.pi / 2)

    def light(self):
        """A soft highlight up and left, so the world reads as a ball."""
        self.add("Light", transform(-0.1, 0.12, 0, 0.62, 0.62),
                 shape("ellipse", (1.0, 1.0, 1.0, 0.12), layer=3))

    def air(self, rgba, reach=2.2):
        k = 1 + reach / self.d
        self.add("Air", transform(0, 0, 0, k, k), shape("ellipse", rgba, layer=1))


def meadow(p):
    """A living world: continents and a lake, trees and grass, drifting clouds."""
    fill = p.b["fill"]
    p.air((*fill, 0.10))
    for _ in range(3):
        x, y = p.inside(0.24)
        p.add("Land", transform(x, y, 0, 1, 1, p.rng.uniform(0, math.tau)),
              shape("polygon", shade(fill, 0.78), layer=3, points=blob(p.rng, 0.13, wobble=0.35)))
    x, y = p.inside(0.25)
    p.add("Lake", transform(x, y, 0, 0.16, 0.11, p.rng.uniform(0, 3)),
          shape("ellipse", (0.35, 0.65, 0.95), (0.2, 0.4, 0.7), 0.1, layer=3))
    p.light()
    for k, a in enumerate(p.around(max(6, int(p.b["r"] * 4)))):
        if k % 3 == 0:
            # A tree: a trunk and a round top.
            p.add("Trunk", p.standing(a, 0.12, 0.5, lift=-0.05), shape("rect", (0.45, 0.3, 0.2),
                                                                     layer=3))
            p.add("Leaves", p.standing(a, 0.6, 0.55, lift=0.35),
                  shape("ellipse", shade(fill, 0.7), shade(fill, 0.45), 0.08, layer=4))
        else:
            p.add("Tuft", p.standing(a, 0.24, 0.26), shape("polygon", shade(fill, 1.25),
                                                             layer=3, count=3.0))
    for _ in range(2):
        # A cloud: a few soft puffs in a row.
        x, y = p.inside(0.28)
        for k in range(3):
            puff = 0.1 if k == 1 else 0.075
            p.add("Cloud", transform(x + (k - 1) * 0.07, y + (0.015 if k == 1 else 0), 0, puff,
                                     puff * 0.8), shape("ellipse", (1, 1, 1, 0.35), layer=4))


def desert(p):
    """A dry rocky world: craters with bright rims and boulders on the surface."""
    fill = p.b["fill"]
    p.air((*fill, 0.08), reach=1.6)
    for k in range(3):
        y = -0.25 + k * 0.22
        w = 2 * math.sqrt(max(0.0, 0.25 - y * y)) * 0.92
        p.add("Dune", transform(0, y, 0, w, 0.07), shape("ellipse", shade(fill, 1.1, 0.5), layer=3))
    for _ in range(4):
        x, y = p.inside(0.3)
        k = p.rng.uniform(0.08, 0.16)
        p.add("Crater", transform(x, y, 0, k, k), shape("ellipse", shade(fill, 0.75),
                                                        shade(fill, 1.3), 0.12, layer=3))
    p.light()
    for a in p.around(max(5, int(p.b["r"] * 3))):
        h = p.rng.uniform(0.3, 0.5)
        p.add("Boulder", p.standing(a, h * 1.3, h, lift=-0.05),
              shape("polygon", shade(fill, 0.7), shade(fill, 0.45), 0.08, layer=3,
                    points=blob(p.rng, 0.5, 7, 0.2)))


def giant(p):
    """A heavy world: cloud bands, a storm, and a ring round it."""
    fill = p.b["fill"]
    p.air((*fill, 0.12), reach=2.6)
    for k in range(5):
        y = -0.32 + k * 0.16
        w = 2 * math.sqrt(max(0.0, 0.25 - y * y)) * 0.96
        p.add("Band", transform(0, y, 0, w, 0.07),
              shape("ellipse", shade(fill, 0.8 if k % 2 else 1.15), layer=3))
    p.add("Storm", transform(0.13, -0.12, 0, 0.16, 0.09),
          shape("ellipse", shade(fill, 0.65), shade(fill, 1.2), 0.15, layer=3))
    p.light()
    p.add("Ring", transform(0, 0, 0, 1.75, 0.42, -0.35),
          shape("ellipse", (0, 0, 0, 0), (*shade(fill, 1.3), 0.7), 0.03, layer=4))
    p.add("Ring Inner", transform(0, 0, 0, 1.5, 0.34, -0.35),
          shape("ellipse", (0, 0, 0, 0), (*shade(fill, 1.1), 0.45), 0.025, layer=4))


def crystal(p):
    """A crystal world: faceted ground and glowing crystals growing out of it."""
    fill = p.b["fill"]
    p.air((*fill, 0.12))
    for k in range(6):
        a = k / 6 * math.tau
        pts = [[0, 0], [round(math.cos(a) * 0.5, 4), round(math.sin(a) * 0.5, 4)],
               [round(math.cos(a + math.tau / 6) * 0.5, 4), round(math.sin(a + math.tau / 6) * 0.5, 4)]]
        p.add("Facet", transform(0, 0, 0, 0.92, 0.92),
              shape("polygon", (*shade(fill, 0.8 + 0.08 * (k % 3)), 0.6), layer=3, points=pts))
    p.light()
    for a in p.around(max(5, int(p.b["r"] * 3)), jitter=0.2):
        h = p.rng.uniform(0.55, 0.95)
        p.add("Crystal", p.standing(a, 0.24, h, lift=-0.06),
              shape("polygon", shade(fill, 1.35), (1, 1, 1, 0.8), 0.06, layer=3, count=4.0))
        p.add("Crystal Glow", p.standing(a, 0.6, h, lift=-0.06),
              shape("ellipse", (*shade(fill, 1.4), 0.25), layer=3, blend="add"))


def ice(p):
    """An ice world: polar caps, cracks in the crust and pale shards."""
    fill = p.b["fill"]
    p.air((0.8, 0.95, 1.0, 0.12))
    for y in (0.36, -0.36):
        p.add("Cap", transform(0, y, 0, 0.5, 0.2), shape("ellipse", (0.96, 0.99, 1.0), layer=3))
    for _ in range(4):
        x, y = p.inside(0.22)
        p.add("Crack", transform(x, y, 0, 0.22, 0.012, p.rng.uniform(0, math.pi)),
              shape("rect", shade(fill, 0.6), layer=3))
    p.light()
    for a in p.around(max(5, int(p.b["r"] * 5))):
        p.add("Shard", p.standing(a, 0.18, p.rng.uniform(0.35, 0.6), lift=-0.04),
              shape("polygon", (0.92, 0.98, 1.0, 0.9), layer=3, count=4.0))


def ocean(p):
    """A water world: islands with a tree or two, and white wave caps."""
    fill = p.b["fill"]
    p.air((*fill, 0.12))
    for _ in range(3):
        x, y = p.inside(0.26)
        p.add("Island", transform(x, y, 0, 1, 1, p.rng.uniform(0, 6)),
              shape("polygon", (0.92, 0.85, 0.55), (0.55, 0.75, 0.35), 0.06, layer=3,
                    points=blob(p.rng, 0.1, 7, 0.3)))
    for _ in range(4):
        x, y = p.inside(0.34)
        p.add("Wave", transform(x, y, 0, 0.12, 0.02), shape("rect", (1, 1, 1, 0.5), layer=3,
                                                            corner_radius=0.5))
    p.light()
    for a in p.around(max(5, int(p.b["r"] * 4))):
        p.add("Foam", p.standing(a, 0.22, 0.08, lift=-0.04),
              shape("ellipse", (0.85, 1.0, 1.0, 0.8), layer=3))


def moon(p):
    """A grey moon: craters, and no air at all."""
    fill = p.b["fill"]
    for _ in range(6):
        x, y = p.inside(0.34)
        k = p.rng.uniform(0.07, 0.17)
        p.add("Crater", transform(x, y, 0, k, k), shape("ellipse", shade(fill, 0.8),
                                                        shade(fill, 1.2), 0.12, layer=3))
    p.light()


def home(p):
    """Home: a little village of houses with lit windows."""
    fill = p.b["fill"]
    p.air((*fill, 0.10))
    for _ in range(3):
        x, y = p.inside(0.26)
        p.add("Field", transform(x, y, 0, 1, 1, p.rng.uniform(0, 6)),
              shape("polygon", shade(fill, 0.82), layer=3, points=blob(p.rng, 0.12, 8, 0.3)))
    p.light()
    for k, a in enumerate(p.around(5, jitter=0.15)):
        if abs(math.cos(a)) < 0.25 and math.sin(a) > 0:
            continue  # the flag stands on top
        wall = [(0.98, 0.92, 0.8), (0.85, 0.9, 1.0), (1.0, 0.85, 0.6)][k % 3]
        p.add("House", p.standing(a, 0.6, 0.48, lift=-0.04),
              shape("rect", wall, (0.3, 0.2, 0.25), 0.06, layer=3, corner_radius=0.1))
        p.add("Roof", p.standing(a, 0.8, 0.36, lift=0.42),
              shape("polygon", (0.55, 0.2, 0.25), (0.3, 0.1, 0.12), 0.06, layer=4, count=3.0))
        p.add("Window", p.standing(a, 0.17, 0.17, lift=0.12),
              shape("rect", (1.0, 0.9, 0.45), (0.3, 0.2, 0.25), 0.1, layer=4))


def sun(p):
    """A sun: a hot glow and a corona of rays that slowly turns."""
    p.add("Glow", transform(0, 0, 0, 1 + 2.4 / p.d, 1 + 2.4 / p.d),
          shape("ellipse", (1.0, 0.7, 0.2, 0.18), layer=1, blend="add"))
    # The corona turns as one; each ray is its own shape, as a spiky outline
    # does not fill cleanly in one.
    corona = p.add("Corona", transform(0, 0, 0, 1, 1), None,
                   spin=script("scripts/world.decay", "Spinner", speed=0.3))
    for k in range(12):
        a = k / 12 * math.tau
        long = 0.2 if k % 2 == 0 else 0.13
        p.s.add(f"{p.pid}-ray-{k}", f"{p.name} Ray",
                transform(math.cos(a) * (0.5 + long * 0.3), math.sin(a) * (0.5 + long * 0.3), 0,
                          0.12, long, a - math.pi / 2),
                parent=corona, look=shape("polygon", (1.0, 0.6, 0.15, 0.6), layer=1,
                                          blend="add", count=3.0))
    for _ in range(4):
        x, y = p.inside(0.3)
        k = p.rng.uniform(0.1, 0.2)
        p.add("Flare", transform(x, y, 0, k, k * 0.8), shape("ellipse", (1.0, 0.95, 0.6), layer=3))
    p.add("Core", transform(-0.06, 0.06, 0, 0.6, 0.6),
          shape("ellipse", (1.0, 0.95, 0.7, 0.5), layer=3))


def hole(p):
    """A black hole: a dark heart in a bright, turning swirl of hot gas."""
    for j, (k, rgba) in enumerate([(4.2, (0.5, 0.25, 0.95, 0.10)),
                                   (2.8, (1.0, 0.5, 0.25, 0.16)),
                                   (1.8, (1.0, 0.8, 0.5, 0.28))]):
        p.add(f"Swirl {j}", transform(0, 0, 0, k, k * 0.55, j * 0.9),
                      shape("ellipse", (0, 0, 0, 0), rgba[:3] + (rgba[3] * 3,), 0.06 / k,
                            layer=1, blend="add"),
                      spin=script("scripts/world.decay", "Swirl", speed=1.8 - j * 0.5))
    p.add("Halo", transform(0, 0, 0, 2.2, 2.2),
          shape("ellipse", (0.45, 0.2, 0.9, 0.18), layer=1, blend="add"))
    p.add("Rim", transform(0, 0, 0, 1.08, 1.08),
          shape("ellipse", (0, 0, 0, 0), (1.0, 0.85, 0.55, 0.9), 0.05, layer=3))


def bouncy(p):
    """A bouncy world: a striped rubber ball with a shine."""
    for k, rgb in enumerate([(1.0, 0.85, 0.25), (0.3, 0.75, 1.0), (1.0, 1.0, 1.0)]):
        p.add(f"Stripe {k}", transform(0, 0, 0, 0.26, 0.98, k * math.pi / 3),
              shape("ellipse", rgb, layer=3))
    p.add("Shine", transform(-0.2, 0.2, 0, 0.22, 0.14, 0.7),
          shape("ellipse", (1.0, 1.0, 1.0, 0.7), layer=4))


def repel(p):
    """A pushback world: it pushes rockets away. Arrows point outwards round a
    slowly turning ring."""
    p.add("Field", transform(0, 0, 0, 1 + 3.0 / p.d, 1 + 3.0 / p.d),
          shape("ellipse", (1.0, 0.4, 0.8, 0.10), (1.0, 0.5, 0.85, 0.5), 0.01, layer=1,
                blend="add"))
    ring = p.add("Arrows", transform(0, 0, 0, 1, 1), None,
                 spin=script("scripts/world.decay", "Swirl", speed=-0.4))
    for k in range(10):
        a = k / 10 * math.tau
        rr = 0.5 + 0.55 / p.d
        p.s.add(f"{p.pid}-arrow-{k}", f"{p.name} Arrow",
                transform(math.cos(a) * rr, math.sin(a) * rr, 0, 0.32 / p.d, 0.28 / p.d,
                          a - math.pi / 2),
                parent=ring, look=shape("polygon", (1.0, 0.6, 0.9, 0.85), layer=2, count=3.0))
    for _ in range(5):
        x, y = p.inside(0.3)
        k = p.rng.uniform(0.08, 0.16)
        p.add("Spark", transform(x, y, 0, k, k), shape("ellipse", (1.0, 0.85, 1.0, 0.6), layer=3))


PAINTERS = dict(meadow=meadow, desert=desert, giant=giant, crystal=crystal, ice=ice,
                ocean=ocean, moon=moon, home=home, sun=sun, hole=hole, bouncy=bouncy, repel=repel)


def paint(s, rng, pid, name, b):
    style = "sun" if b.get("sun") else "hole" if b.get("hole") else b.get("style", "meadow")
    PAINTERS[style](Painter(s, rng, pid, name, b))
