"""The six levels, as data. tools/level.py turns each into a scene.

A level is planets (`bodies`), launchers on them, the planet Pip starts on
and the home planet to reach. Every launcher carries one rocket.

`solution` is how the tests finish the level with every star: a list of
launches, each (launcher index, aim in frames of D held (A if negative),
seconds after the level starts). Space stars are placed on the solution's own
flight path, at the fractions given, so every star can be had.
"""

# A body: x, y, r, colour; "density" makes it heavier; "sun" burns;
# "orbit": (centre x, centre y, radius, radians a second, phase) moves it.
GREEN = ((0.36, 0.78, 0.42), (0.16, 0.42, 0.22))
ORANGE = ((0.98, 0.58, 0.26), (0.58, 0.26, 0.10))
PURPLE = ((0.66, 0.42, 0.92), (0.34, 0.18, 0.52))
BLUE = ((0.48, 0.72, 0.98), (0.20, 0.36, 0.62))
HOME = ((0.95, 0.36, 0.42), (0.52, 0.14, 0.20))
GREY = ((0.62, 0.62, 0.70), (0.32, 0.32, 0.40))
SUN = ((1.0, 0.80, 0.25), (1.0, 0.55, 0.15))


def body(x, y, r, look, **extra):
    return dict(x=x, y=y, r=r, fill=look[0], stroke=look[1], **extra)


LEVELS = [
    dict(
        title="First Flight",
        hint="Walk onto the launcher and press Space to board",
        bodies=[body(0, 0, 2.2, GREEN), body(12, 2, 2.0, HOME)],
        start=(0, 100),
        home=1,
        launchers=[dict(body=0, deg=35, power=8.0, preview=4.0)],
        walk_stars=[(0, 170)],
        solution=[(0, 30, 2.0)],
        space_stars=[(0, 0.35), (0, 0.7)],
    ),
    dict(
        title="In the Way",
        hint="A planet's pull bends a flight. Go round it",
        bodies=[body(0, 0, 2.0, GREEN), body(7.5, 1.0, 1.7, PURPLE), body(15, 0, 2.0, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=0, power=8.0, preview=1.6)],
        walk_stars=[(0, 220)],
        solution=[(0, 30, 2.0)],
        space_stars=[(0, 0.3), (0, 0.6)],
    ),
    dict(
        title="Stepping Stones",
        hint="Too far for one rocket. Land on the middle world first",
        bodies=[body(0, 0, 2.0, GREEN), body(6.5, -2.5, 2.2, ORANGE), body(18, 4, 2.0, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=-20, power=5.0, preview=1.4),
                   dict(body=1, deg=40, power=8.0, preview=1.4)],
        walk_stars=[(1, 250)],
        solution=[(0, 0, 2.0), (1, 17, 8.0)],
        space_stars=[(0, 0.5), (1, 0.5)],
    ),
    dict(
        title="Slingshot",
        hint="Home is behind the big world. Let it swing you round",
        bodies=[body(0, 0, 1.8, GREEN), body(9, 1, 2.6, BLUE, density=2.5),
                body(6, -7, 1.6, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=60, power=6.5, preview=1.0)],
        walk_stars=[(0, 200)],
        solution=[(0, 5, 2.0)],
        space_stars=[(0, 0.3), (0, 0.65)],
    ),
    dict(
        title="Sun Dance",
        hint="The sun pulls hard and burns harder",
        bodies=[body(0, 0, 1.8, GREEN), body(9, 0.5, 1.6, SUN, density=3.0, sun=True),
                body(18, 0, 2.0, HOME), body(9, 7, 1.2, GREY)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=10, power=8.5, preview=1.0)],
        walk_stars=[(0, 230)],
        solution=[(0, 56, 2.0)],
        space_stars=[(0, 0.3), (0, 0.6)],
    ),
    dict(
        title="Moving Target",
        hint="Home will not wait. Launch when the moon comes round",
        bodies=[body(0, 0, 2.0, GREEN), body(13, 0, 2.4, PURPLE, density=2.0),
                body(13, 4.5, 0.9, HOME, orbit=(13, 0, 4.5, 0.8, 2.0))],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=20, power=8.5, preview=1.2)],
        walk_stars=[(0, 200)],
        solution=[(0, -6, 4.5)],
        space_stars=[(0, 0.35), (0, 0.65)],
    ),
]
