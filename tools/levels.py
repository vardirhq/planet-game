"""The levels, as data. tools/level.py turns each into a scene.

A level is planets (`bodies`), launchers on them, the planet Pip starts on
and the home planet to reach. Every launcher carries one rocket.

`solution` is how the tests finish the level with every star: a list of
launches, each (launcher index, aim in frames of D held (A if negative),
seconds after the level starts, and on an adjustable launcher frames of E held
(Q if negative)).

A launcher's power is fixed unless it has `min_power` and `max_power`; then
Q and E set it between them, starting from `power`. `turns=False` locks its
aim straight up from the pad. Space stars are placed on the solution's own
flight path, at the fractions given, so every star can be had.

A level with no launchers is crossed on foot: Pip jumps from world to world,
and `walk_steps` is how the tests do it. Reaching home on foot wins any level.
A walk star may give a height above the surface, for stars reached by jumping.

A planet may spin (`spin`, radians a second, anticlockwise), carrying its
launchers, switches and Pip round; be icy (`ice`), so Pip slides; or start with
its pull off (`off`). `switches` stand on a planet's surface; flipping one
turns its `target` planet's pull on rockets on or off. `flips` lists the
switches the solution flips, each as (switch index, before which launch).

A launcher may be `dead`: it needs a battery, which Pip picks up by walking
into it and fits by walking onto the pad. `batteries` and stranded `friends`
are (planet, degrees, before which launch the tests pick them up); a level
with friends is only won once Pip has found every one.

`belts` are rings of asteroids circling a point. They have no pull, but a
rocket that touches one is smashed, so a belt is crossed through its gaps.
"""

# A body: x, y, r, colour; "density" makes it heavier; "sun" burns;
# "orbit": (centre x, centre y, radius, radians a second, phase) moves it.
GREEN = ((0.36, 0.78, 0.42), (0.16, 0.42, 0.22), "meadow")
ORANGE = ((0.98, 0.58, 0.26), (0.58, 0.26, 0.10), "desert")
PURPLE = ((0.66, 0.42, 0.92), (0.34, 0.18, 0.52), "crystal")
BLUE = ((0.48, 0.72, 0.98), (0.20, 0.36, 0.62), "giant")
HOME = ((0.95, 0.36, 0.42), (0.52, 0.14, 0.20), "home")
GREY = ((0.62, 0.62, 0.70), (0.32, 0.32, 0.40), "moon")
SUN = ((1.0, 0.80, 0.25), (1.0, 0.55, 0.15), "sun")
ICE = ((0.72, 0.9, 1.0), (0.32, 0.5, 0.7), "ice")
TEAL = ((0.3, 0.8, 0.75), (0.1, 0.4, 0.38), "ocean")


def body(x, y, r, look, **extra):
    """A planet; its look is (fill, stroke, style), the style naming how tools/looks.py draws it."""
    return dict(x=x, y=y, r=r, fill=look[0], stroke=look[1], style=look[2], **extra)


def belt(x, y, radius, speed, count, gaps, phase=0.0, size=0.5):
    """`count` rock slots round (x, y), the slots in `gaps` left empty.

    `speed` is in radians a second, positive anticlockwise.
    """
    return dict(x=x, y=y, radius=radius, speed=speed, count=count, gaps=gaps,
                phase=phase, size=size)


def rocks(level):
    """Every asteroid in a level: its orbit and its size."""
    out = []
    for b in level.get("belts", []):
        for k in range(b["count"]):
            if k in b["gaps"]:
                continue
            # Sizes vary a little, the same way every time.
            size = b["size"] * (0.85 + 0.3 * ((k * 0.618) % 1.0))
            phase = b["phase"] + k * 6.283185307179586 / b["count"]
            out.append(dict(orbit=(b["x"], b["y"], b["radius"], b["speed"], phase),
                            size=round(size, 3)))
    return out


LEVELS = [
    dict(
        title="Small Steps",
        hint="A and D to walk, Space to jump. Jump across to the red world",
        bodies=[body(0, 0, 2.2, GREEN), body(5.6, 1.6, 1.2, TEAL), body(10.2, -0.4, 1.8, HOME)],
        start=(0, 100),
        home=2,
        launchers=[],
        walk_stars=[(0, 220), (0, 30, 1.4), (1, 90)],
        # ("on", planet, degrees) puts Pip on a surface; the rest are test steps.
        walk_steps=[("on", 0, 220), "wait:0.4", ("on", 0, 24), "wait:0.3", "key:Space",
                    "wait:1.6", ("on", 1, 90), "wait:0.4", ("on", 1, -24), "wait:0.3",
                    "key:Space", "wait:1.6"],
        solution=[],
        space_stars=[],
    ),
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
        solution=[(0, 5, 2.4)],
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
        solution=[(0, 56, 2.4)],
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
    dict(
        title="Rock Ring",
        hint="Rocks circle home. Launch when a gap comes round",
        bodies=[body(0, 0, 2.0, GREEN), body(12, 1, 1.8, HOME)],
        belts=[belt(12, 1, 4.0, 0.6, 16, [0, 1, 8, 9], phase=1.2)],
        start=(0, 90),
        home=1,
        launchers=[dict(body=0, deg=15, power=8.5, preview=1.2)],
        walk_stars=[(0, 200)],
        solution=[(0, 5, 7.0)],
        space_stars=[(0, 0.3), (0, 0.62)],
    ),
    dict(
        title="Two Rings",
        hint="Both belts have gaps. Wait until they line up",
        bodies=[body(0, 0, 1.8, GREEN), body(15, -1, 1.8, HOME)],
        belts=[belt(0, 0, 4.2, -0.5, 16, [0, 1, 8, 9], phase=2.4),
               belt(15, -1, 4.0, 0.6, 16, [0, 1, 8, 9], phase=1.047)],
        start=(0, 90),
        home=1,
        launchers=[dict(body=0, deg=0, power=8.5, preview=1.0)],
        walk_stars=[(0, 180)],
        solution=[(0, -5, 11.6)],
        space_stars=[(0, 0.4), (0, 0.7)],
    ),
    dict(
        title="Gauntlet",
        hint="Swing round the big world and through the rocks",
        bodies=[body(0, 0, 1.8, GREEN), body(9, 1, 2.6, BLUE, density=2.5),
                body(6, -7, 1.6, HOME)],
        belts=[belt(6, -7, 3.4, 0.9, 14, [0, 7])],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=60, power=6.5, preview=1.0)],
        walk_stars=[(0, 200)],
        solution=[(0, 7, 4.8)],
        space_stars=[(0, 0.3), (0, 0.6)],
    ),
    dict(
        title="More Power",
        hint="This launcher cannot turn. Hold E for more power",
        bodies=[body(0, 0, 2.2, GREEN, density=4.0), body(3.95, 6.85, 1.4, HOME)],
        start=(0, 150),
        home=1,
        launchers=[dict(body=0, deg=60, power=5.5, min_power=4.0, max_power=11.0,
                        turns=False, preview=0.8)],
        walk_stars=[(0, 260)],
        solution=[(0, 0, 3.6, 70)],
        space_stars=[(0, 0.35), (0, 0.7)],
    ),
    dict(
        title="Easy Does It",
        hint="Too fast and the sun gets you. Q for less power",
        bodies=[body(0, 0, 2.0, GREEN), body(7.3, -1.5, 1.3, SUN, density=2.8, sun=True),
                body(11.1, -6.8, 1.6, HOME)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=60, power=8.0, min_power=4.0, max_power=10.0,
                        preview=1.0)],
        walk_stars=[(0, 230)],
        solution=[(0, 20, 3.4, -42)],
        space_stars=[(0, 0.3), (0, 0.6)],
    ),
    dict(
        title="Last Stop",
        hint="Home is ringed with rocks. Power decides when you get there",
        bodies=[body(0, 0, 2.2, GREEN, density=4.0), body(6.23, 6.23, 1.4, HOME)],
        belts=[belt(6.23, 6.23, 3.0, 0.6, 12, [0, 6])],
        start=(0, 150),
        home=1,
        launchers=[dict(body=0, deg=45, power=6.5, min_power=4.0, max_power=12.0,
                        turns=False, preview=0.8)],
        walk_stars=[(0, 250)],
        solution=[(0, 0, 6.2, 66)],
        space_stars=[(0, 0.3), (0, 0.6)],
    ),
    dict(
        title="Turntable",
        hint="This world spins. Board, then launch when home comes round",
        bodies=[body(0, 0, 2.2, GREEN, spin=0.4), body(13, 3, 2.0, HOME)],
        start=(0, 200),
        home=1,
        launchers=[dict(body=0, deg=268, power=8.0, turns=False, preview=1.0)],
        walk_stars=[(0, 120)],
        solution=[(0, 0, 4.55)],
        space_stars=[(0, 0.35), (0, 0.7)],
    ),
    dict(
        title="Off Switch",
        hint="The blue world pulls you off course. Flip the switch first",
        bodies=[body(0, 0, 2.0, GREEN), body(7.5, -1.5, 1.7, BLUE, density=6.0),
                body(15, 2, 2.0, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=13, power=8.0, turns=False, preview=1.0)],
        switches=[dict(body=0, deg=140, target=1)],
        flips=[(0, 0)],
        walk_stars=[(0, 230)],
        solution=[(0, 0, 3.0)],
        space_stars=[(0, 0.3), (0, 0.65)],
    ),
    dict(
        title="Thin Ice",
        hint="Ice is slippery. Ease onto the launcher",
        bodies=[body(0, 0, 2.0, ORANGE), body(6.5, 2.5, 2.2, ICE, ice=True),
                body(18, -4, 2.0, HOME)],
        start=(0, 270),
        home=2,
        launchers=[dict(body=0, deg=20, power=5.0, preview=1.4),
                   dict(body=1, deg=-40, power=8.0, preview=1.4)],
        walk_stars=[(1, 110)],
        solution=[(0, 0, 2.0), (1, -17, 8.0)],
        space_stars=[(0, 0.5), (1, 0.5)],
    ),
    dict(
        title="Spare Part",
        hint="This launcher has no power. Jump over to the little world for a battery",
        bodies=[body(0, 0, 2.2, GREEN), body(4.4, -3.6, 1.0, ORANGE), body(13, 3, 2.0, HOME)],
        start=(0, 100),
        home=2,
        launchers=[dict(body=0, deg=35, power=8.0, preview=1.0, dead=True)],
        batteries=[(1, -60, 0)],
        walk_stars=[(0, 200)],
        solution=[(0, 30, 3.2)],
        space_stars=[(0, 0.35), (0, 0.7)],
    ),
    dict(
        title="Stranded",
        hint="Someone is stranded on the crystal world. Pick them up on the way home",
        bodies=[body(0, 0, 2.0, GREEN), body(8, 1.5, 1.8, PURPLE), body(9, 11, 2.0, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=10, power=6.5, preview=1.0),
                   dict(body=1, deg=70, power=8.0, preview=1.0)],
        friends=[(1, 250, 1)],
        walk_stars=[(1, 330)],
        solution=[(0, 0, 2.0), (1, -20, 8.0)],
        space_stars=[(0, 0.5), (1, 0.5)],
    ),
    dict(
        title="Wrong Way",
        hint="The launcher faces away from home. Trust the pull",
        bodies=[body(0, 0, 1.4, GREEN), body(0, 8, 3.0, HOME, density=2.0)],
        start=(0, 60),
        home=1,
        launchers=[dict(body=0, deg=-90, power=5.0, preview=1.2)],
        walk_stars=[(0, 180)],
        solution=[(0, 50, 2.4)],
        space_stars=[(0, 0.3), (0, 0.65)],
    ),
    dict(
        title="Boomerang",
        hint="Home is just below. The way there goes out and back round",
        bodies=[body(0, 0, 2.0, GREEN), body(10, 0, 2.4, BLUE, density=3.0),
                body(0.5, -6.5, 1.5, HOME)],
        start=(0, 110),
        home=2,
        launchers=[dict(body=0, deg=20, power=7.5, preview=1.0)],
        walk_stars=[(0, 200)],
        solution=[(0, -30, 2.4)],
        space_stars=[(0, 0.35), (0, 0.7)],
    ),
    dict(
        title="S-Bend",
        hint="Two heavy worlds. Weave between them",
        bodies=[body(0, 0, 1.8, GREEN), body(7, 3, 1.8, BLUE, density=3.0),
                body(14, -3, 1.8, ORANGE, density=3.0), body(20, 3, 1.3, HOME)],
        start=(0, 90),
        home=3,
        launchers=[dict(body=0, deg=20, power=7.0, preview=0.9)],
        walk_stars=[(0, 220)],
        solution=[(0, 58, 2.4)],
        space_stars=[(0, 0.35), (0, 0.5)],
    ),
    dict(
        title="Long Way Round",
        hint="Home hides under the big world. Go over the top and round",
        bodies=[body(0, 0, 1.8, GREEN), body(9, 0, 2.6, PURPLE, density=3.0),
                body(9, -4.2, 1.0, HOME)],
        start=(0, 120),
        home=2,
        launchers=[dict(body=0, deg=60, power=7.0, preview=0.9)],
        walk_stars=[(0, 230)],
        solution=[(0, -20, 2.4)],
        space_stars=[(0, 0.3), (0, 0.7)],
    ),
    dict(
        title="Between Fires",
        hint="Two suns, and one narrow way between them",
        bodies=[body(0, 0, 2.0, GREEN), body(8, 3.2, 1.3, SUN, density=3.0, sun=True),
                body(8, -3.2, 1.3, SUN, density=3.0, sun=True), body(16, 0, 1.8, HOME)],
        start=(0, 120),
        home=3,
        launchers=[dict(body=0, deg=25, power=8.0, preview=0.8)],
        walk_stars=[(0, 220)],
        solution=[(0, 44, 2.4)],
        space_stars=[(0, 0.3), (0, 0.65)],
    ),
    dict(
        title="Gravity Assist",
        hint="Too weak to get there alone. Borrow a push from the moon",
        bodies=[body(0, 0, 2.0, GREEN),
                body(9, 0, 1.4, BLUE, density=6.0, orbit=(9, 0, 4.0, 0.7, 0.0)),
                body(20, 3, 1.2, HOME)],
        start=(0, 120),
        home=2,
        launchers=[dict(body=0, deg=10, power=4.5, preview=0.8)],
        walk_stars=[(0, 210)],
        solution=[(0, 58, 7.5)],
        space_stars=[(0, 0.3), (0, 0.7)],
    ),
    dict(
        title="Escape",
        hint="This world is heavy. Hold E until you can break free",
        bodies=[body(0, 0, 1.6, ORANGE, density=5.0), body(16, 4, 2.0, HOME)],
        start=(0, 110),
        home=1,
        launchers=[dict(body=0, deg=20, power=6.0, min_power=5.0, max_power=12.0,
                        preview=0.8)],
        walk_stars=[(0, 220)],
        solution=[(0, 6, 3.6, 100)],
        space_stars=[(0, 0.3), (0, 0.65)],
    ),
    dict(
        title="Breakout",
        hint="Rocks circle your own world. Wait for the gap to come round",
        bodies=[body(0, 0, 1.8, GREEN), body(12, 2, 1.8, HOME)],
        belts=[belt(0, 0, 3.6, 0.7, 14, [0, 1], phase=3.15)],
        start=(0, 120),
        home=1,
        launchers=[dict(body=0, deg=10, power=8.0, preview=1.2)],
        walk_stars=[(0, 220)],
        solution=[(0, 1, 3.75)],
        space_stars=[(0, 0.4), (0, 0.7)],
    ),
    dict(
        title="Lead the Gap",
        hint="The gap moves while you fly. Aim for where it will be",
        bodies=[body(0, 0, 1.8, GREEN), body(20, 0, 1.6, HOME)],
        belts=[belt(20, 0, 5.0, 0.35, 20, [0, 1])],
        start=(0, 120),
        home=1,
        launchers=[dict(body=0, deg=5, power=7.0, preview=1.0)],
        walk_stars=[(0, 230)],
        solution=[(0, 7, 6.3)],
        space_stars=[(0, 0.3), (0, 0.6)],
    ),
    dict(
        title="Windmills",
        hint="Slip between the turning blades",
        bodies=[body(0, 0, 1.8, GREEN), body(17, 0, 1.8, HOME)],
        belts=[belt(6, 0.6, 1.6, 0.6, 2, [], size=0.5),
               belt(11, 0.4, 1.6, -0.48, 2, [], phase=0.3, size=0.5)],
        start=(0, 120),
        home=1,
        launchers=[dict(body=0, deg=0, power=8.0, preview=1.0)],
        walk_stars=[(0, 220)],
        solution=[(0, -3, 2.4)],
        space_stars=[(0, 0.25), (0, 0.75)],
    ),
    dict(
        title="Counter Spin",
        hint="Two rings turning opposite ways. Go when both gaps line up",
        bodies=[body(0, 0, 1.8, GREEN), body(14, 0, 1.6, HOME)],
        belts=[belt(14, 0, 3.2, 0.4, 12, [0, 1, 2], phase=0.618),
               belt(14, 0, 4.6, -0.3, 18, [0, 1, 2], phase=4.293)],
        start=(0, 120),
        home=1,
        launchers=[dict(body=0, deg=0, power=8.0, preview=0.9)],
        walk_stars=[(0, 220)],
        solution=[(0, -1, 3.5)],
        space_stars=[(0, 0.3), (0, 0.55)],
    ),
    dict(
        title="Minefield",
        hint="These rocks sit still. Find the one way through",
        bodies=[body(0, 0, 1.8, GREEN), body(10, 1, 2.2, BLUE, density=3.0),
                body(6, -7, 1.6, HOME)],
        belts=[belt(10, 1, 6.0, 0.0, 25, [10, 11, 19, 20], size=0.4)],
        start=(0, 120),
        home=2,
        launchers=[dict(body=0, deg=40, power=6.5, preview=1.4)],
        walk_stars=[(0, 220)],
        solution=[(0, -7, 2.4)],
        space_stars=[(0, 0.3), (0, 0.6)],
    ),
    dict(
        title="Spin Cycle",
        hint="Your world keeps turning while you aim. Follow home round",
        bodies=[body(0, 0, 2.0, GREEN, spin=0.8),
                body(9, 0.5, 1.4, SUN, density=3.0, sun=True), body(17, 0, 1.8, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=133, power=8.5, preview=1.0)],
        walk_stars=[(0, 270)],
        solution=[(0, 0, 4.5)],
        space_stars=[(0, 0.3), (0, 0.7)],
    ),
    dict(
        title="Carousel",
        hint="Your world turns and home goes round. Launch when they line up",
        bodies=[body(0, 0, 2.0, GREEN, spin=0.5), body(12, 0, 1.8, PURPLE, density=2.0),
                body(12, 3.5, 0.9, HOME, orbit=(12, 0, 3.5, 0.6, 4.9))],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=186.2, power=8.5, turns=False, preview=1.0)],
        walk_stars=[(0, 300)],
        solution=[(0, 0, 6.3)],
        space_stars=[(0, 0.3), (0, 0.6)],
    ),
    dict(
        title="On Switch",
        hint="This time you need the blue world's pull. Switch it on",
        bodies=[body(0, 0, 1.8, GREEN), body(9, 0, 2.2, BLUE, density=4.0, off=True),
                body(6, -7, 1.6, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=50, power=6.5, preview=1.0)],
        switches=[dict(body=0, deg=150, target=1)],
        flips=[(0, 0)],
        walk_stars=[(0, 230)],
        solution=[(0, 0, 3.4)],
        space_stars=[(0, 0.3), (0, 0.65)],
    ),
    dict(
        title="Both Ways",
        hint="The blue world's pull helps you once, then gets in the way",
        bodies=[body(0, 0, 1.8, GREEN), body(9, 0, 2.2, BLUE, density=4.0),
                body(6, -7, 1.6, ORANGE), body(17, -3, 1.6, HOME)],
        start=(0, 90),
        home=3,
        launchers=[dict(body=0, deg=50, power=6.5, preview=1.0),
                   dict(body=2, deg=20, power=6.0, preview=1.0)],
        switches=[dict(body=2, deg=160, target=1)],
        flips=[(0, 1)],
        walk_stars=[(2, 250)],
        solution=[(0, 0, 2.4), (1, 2, 10.0)],
        space_stars=[(0, 0.5), (1, 0.5)],
    ),
    dict(
        title="Bring a Spare",
        hint="The launcher over there is dead. Take this battery with you",
        bodies=[body(0, 0, 2.0, GREEN), body(8, -3, 1.8, ORANGE), body(16, 2, 2.0, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=-10, power=6.5, preview=1.0),
                   dict(body=1, deg=30, power=7.5, preview=1.0, dead=True)],
        batteries=[(0, 200, 0)],
        walk_stars=[(1, 250)],
        solution=[(0, 20, 3.0), (1, 0, 9.0)],
        space_stars=[(0, 0.5), (1, 0.5)],
    ),
    dict(
        title="Detour",
        hint="Someone is waiting up on the blue world. Home can wait",
        bodies=[body(0, 0, 2.0, GREEN), body(7, 6, 1.6, TEAL), body(15, 0, 2.0, HOME),
                body(7.5, -1, 1.4, GREY, density=3.0)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=40, power=7.0, preview=1.0),
                   dict(body=1, deg=-30, power=7.0, preview=1.0)],
        friends=[(1, 120, 1)],
        walk_stars=[(1, 60)],
        solution=[(0, -14, 2.4), (1, -5, 9.0)],
        space_stars=[(0, 0.5), (1, 0.5)],
    ),
    dict(
        title="Stuck Together",
        hint="They are stuck because their launcher is dead. Bring a battery",
        bodies=[body(0, 0, 2.0, GREEN), body(9, 4, 1.8, PURPLE), body(10, -6, 2.0, HOME),
                body(12, -0.5, 1.6, BLUE, density=3.0)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=20, power=7.0, preview=1.0),
                   dict(body=1, deg=0, power=6.0, preview=1.0, dead=True)],
        batteries=[(0, 230, 0)],
        friends=[(1, 130, 1)],
        walk_stars=[(1, 200)],
        solution=[(0, -15, 3.0), (1, 17, 10.0)],
        space_stars=[(0, 0.5), (1, 0.5)],
    ),
    dict(
        title="Round Trip",
        hint="Two friends on two worlds. Collect them both",
        bodies=[body(0, 0, 1.8, GREEN), body(6, 5, 1.4, TEAL), body(12, 0, 1.4, ORANGE),
                body(18, 5, 1.8, HOME)],
        start=(0, 90),
        home=3,
        launchers=[dict(body=0, deg=50, power=6.5, preview=1.0),
                   dict(body=1, deg=-40, power=6.5, preview=1.0),
                   dict(body=2, deg=50, power=6.5, preview=1.0)],
        friends=[(1, 120, 1), (2, 250, 2)],
        walk_stars=[(0, 220)],
        solution=[(0, 16, 2.4), (1, 0, 9.0), (2, 19, 15.0)],
        space_stars=[(0, 0.5), (2, 0.5)],
    ),
]



# The worlds of the galaxy map, one page each, and their levels in order.
# World 1 is the rocket and the pull of planets and suns, used every way we
# could think of. Each world after it brings in an idea of its own.
# (name, colour, level titles, theme)
#
# A theme gives a world its own sky: the colour of space, the nebulae's hues
# and the far galaxies' tint. `looks` swaps the look of its ordinary planets
# for the world's own, by style; suns, home, heavy giants, ice and any planet
# a hint names by colour keep theirs.
_BY_TITLE = {level["title"]: level for level in LEVELS}
WORLD_LEVELS = [
    ("The Cradle", (0.45, 0.9, 0.5), [
        "Small Steps", "First Flight", "In the Way", "Stepping Stones", "Wrong Way",
        "Slingshot", "Boomerang", "S-Bend", "Long Way Round", "Sun Dance",
        "Between Fires", "Moving Target", "Gravity Assist", "More Power", "Escape",
        "Easy Does It"],
     dict(space=(0.05, 0.04, 0.12),
          nebulae=[(0.5, 0.3, 0.9), (0.2, 0.5, 0.9), (0.9, 0.3, 0.6), (0.2, 0.8, 0.7)],
          galaxies=(0.85, 0.8, 1.0), looks={})),
    ("Rock Belt", (0.75, 0.75, 0.85), [
        "Rock Ring", "Breakout", "Two Rings", "Lead the Gap", "Windmills", "Gauntlet",
        "Counter Spin", "Minefield", "Last Stop"],
     dict(space=(0.08, 0.05, 0.04),
          nebulae=[(0.9, 0.5, 0.2), (0.8, 0.35, 0.15), (0.75, 0.6, 0.35)],
          galaxies=(1.0, 0.85, 0.65), looks={"meadow": ORANGE, "ocean": GREY})),
    ("Odd Worlds", (0.5, 0.9, 1.0), [
        "Turntable", "Spin Cycle", "Carousel", "Off Switch", "On Switch", "Both Ways",
        "Thin Ice"],
     dict(space=(0.02, 0.06, 0.09),
          nebulae=[(0.2, 0.9, 0.7), (0.2, 0.6, 0.95), (0.4, 0.95, 0.5)],
          galaxies=(0.7, 1.0, 0.95), looks={"meadow": TEAL, "desert": PURPLE})),
    ("Lost & Found", (0.8, 0.6, 1.0), [
        "Spare Part", "Bring a Spare", "Stranded", "Detour", "Stuck Together",
        "Round Trip"],
     dict(space=(0.07, 0.03, 0.10),
          nebulae=[(0.8, 0.3, 0.9), (0.95, 0.4, 0.6), (0.5, 0.3, 0.95)],
          galaxies=(1.0, 0.75, 0.95), looks={"meadow": GREY, "desert": PURPLE})),
]
LEVELS = []
WORLDS = []     # (name, colour, first, last level number)
for w, (name, rgb, titles, theme) in enumerate(WORLD_LEVELS):
    first = len(LEVELS) + 1
    for k, title in enumerate(titles):
        level = _BY_TITLE[title]
        # Shown as world-stage, as in "2-3".
        level["label"] = f"{w + 1}-{k + 1}"
        level["theme"] = theme
        for b in level["bodies"]:
            look = theme["looks"].get(b["style"])
            if look and not (b.get("sun") or b.get("ice")):
                b["fill"], b["stroke"], b["style"] = look
        LEVELS.append(level)
    WORLDS.append((name, rgb, first, len(LEVELS)))
assert len(LEVELS) == len(_BY_TITLE), "every level belongs to exactly one world"
