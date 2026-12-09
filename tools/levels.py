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

A planet with a `slide` (x, y) sits on a track: a switch with `moves` (a
lever) slides it from where it starts to that end, and back. A `swing` bows
the track sideways, by that share of its length. A lever with `also` slides a
second planet at the same time: two planets on each other's tracks swap. A switch with
`button` is a big button pressed by a rocket landing on its planet; `rings`
maps a launch of the solution to the button world it is fired at, and that
rocket comes back to its pad. A level with
`needs_flips` is a puzzle: the tools check that, as it starts, no shot from
any launcher reaches home.

A launcher may be `dead`: it needs a battery, which Pip picks up by walking
into it and fits by walking onto the pad. `batteries` and stranded `friends`
are (planet, degrees, before which launch the tests pick them up); a level
with friends is only won once Pip has found every one.

A `hollow` planet is a shell with a door (`door`, degrees round, and
`door_width`): outside it pulls like any planet, inside it has no pull at all,
and a rocket gets in or out only through the door. Whatever is inside is
reached that way.

A level may have a `shark` (x, y): it swims after a flying rocket and eats it
if it gets near, and stays wherever it got to when the rocket lands.

A boss is a hollow planet with `spots`, sore spots given in degrees round
it. Its mouth, the door, is shut until every spot is hit. A rocket that lands
on a sore spot hurts it and comes back to its pad, and the boss turns `turn`
degrees; `hits` maps a launch of the solution to the spot it hits. Landing on
it anywhere else does nothing.

A `hole` body is a black hole: tiny and very heavy, and a rocket that
touches it is lost. `wormholes` are pairs of ends, (x, y) each: a rocket that
flies into one comes out of the other at the same speed. A level with
`needs_wormhole` is checked to be impossible without it.

A `bouncy` planet throws back a rocket that touches it, as fast as it came;
nothing lands on it. A level with `needs_bounce` is checked to be impossible
if its bouncy planets were ordinary ones. A planet with a negative `density`
pushes rockets away instead of pulling them.

`winds` are patches of solar wind, (x, y, radius, ax, ay) each: inside one a
rocket is pushed steadily by (ax, ay), on top of every pull. A level with
`needs_wind` is checked to be impossible without them.

A planet with `recoil` (and a `slide` track) is kicked to the other end of
its track whenever a rocket launched from it lands safely somewhere else.
A boss with a `slide` flinches to the other end of its track at each hit,
carrying its `rider` (a body marked `ridden`, with the same track) along.

A `rush` level gives that many seconds to get home, counted on the real
clock, aiming and all; then home flies off and the level starts again.
`clocks` are placed like space stars, and each one flown through is worth five
seconds more. The tools check the solution leaves time to spare.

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
BOUNCY = ((1.0, 0.35, 0.5), (0.6, 0.12, 0.25), "bouncy")
REPEL = ((0.55, 0.15, 0.6), (1.0, 0.5, 0.85), "repel")
HOLE = ((0.02, 0.0, 0.04), (1.0, 0.7, 0.4), "hole")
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


class Hazards(list):
    """A level's asteroids, carrying its wormholes along with them: the two
    are what a flight meets besides planets."""
    portals = ()
    winds = ()


def rocks(level):
    """Every asteroid in a level, its orbit and size, and its wormholes' ends
    as `portals`: a flat list, paired 0-1, 2-3 and so on."""
    out = Hazards()
    out.portals = [end for pair in level.get("wormholes", []) for end in pair]
    out.winds = [tuple(w) for w in level.get("winds", [])]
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
        launchers=[dict(body=0, deg=35, power=8.0)],
        walk_stars=[(0, 170)],
        solution=[(0, 30)],
        space_stars=[(0, 0.35), (0, 0.7)],
    ),
    dict(
        title="In the Way",
        hint="A planet's pull bends a flight. Go round it",
        bodies=[body(0, 0, 2.0, GREEN), body(7.5, 1.0, 1.7, PURPLE), body(15, 0, 2.0, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=0, power=8.0)],
        walk_stars=[(0, 220)],
        solution=[(0, 30)],
        space_stars=[(0, 0.3), (0, 0.6)],
    ),
    dict(
        title="Stepping Stones",
        hint="Too far for one rocket. Land on the middle world first",
        bodies=[body(0, 0, 2.0, GREEN), body(6.5, -2.5, 2.2, ORANGE), body(18, 4, 2.0, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=-20, power=5.0),
                   dict(body=1, deg=40, power=8.0)],
        walk_stars=[(1, 250)],
        solution=[(0, 0), (1, 17)],
        space_stars=[(0, 0.5), (1, 0.5)],
    ),
    dict(
        title="Slingshot",
        hint="Home is behind the big world. Let it swing you round",
        bodies=[body(0, 0, 1.8, GREEN), body(9, 1, 2.6, BLUE, density=2.5),
                body(6, -7, 1.6, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=60, power=6.5)],
        walk_stars=[(0, 200)],
        solution=[(0, 5)],
        space_stars=[(0, 0.3), (0, 0.65)],
    ),
    dict(
        title="Sun Dance",
        hint="The sun pulls hard and burns harder",
        bodies=[body(0, 0, 1.8, GREEN), body(9, 0.5, 1.6, SUN, density=3.0, sun=True),
                body(18, 0, 2.0, HOME), body(9, 7, 1.2, GREY)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=10, power=8.5)],
        walk_stars=[(0, 230)],
        solution=[(0, 56)],
        space_stars=[(0, 0.3), (0, 0.6)],
    ),
    dict(
        title="Moving Target",
        hint="Home will not wait. Launch when the moon comes round",
        bodies=[body(0, 0, 2.0, GREEN), body(13, 0, 2.4, PURPLE, density=2.0),
                body(13, 4.5, 0.9, HOME, orbit=(13, 0, 4.5, 0.8, 2.0))],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=20, power=8.5)],
        walk_stars=[(0, 200)],
        solution=[(0, 8)],
        space_stars=[(0, 0.35), (0, 0.65)],
    ),
    dict(
        title="More Power",
        hint="This launcher cannot turn. Hold E for more power",
        bodies=[body(0, 0, 2.2, GREEN, density=4.0), body(3.95, 6.85, 1.4, HOME)],
        start=(0, 150),
        home=1,
        launchers=[dict(body=0, deg=60, power=5.5, min_power=4.0, max_power=11.0,
                        turns=False)],
        walk_stars=[(0, 260)],
        solution=[(0, 0, 70)],
        space_stars=[(0, 0.35), (0, 0.7)],
    ),
    dict(
        title="Easy Does It",
        hint="Too fast and the sun gets you. Q for less power",
        bodies=[body(0, 0, 2.0, GREEN), body(7.3, -1.5, 1.3, SUN, density=2.8, sun=True),
                body(11.1, -6.8, 1.6, HOME)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=60, power=8.0, min_power=4.0, max_power=10.0)],
        walk_stars=[(0, 230)],
        solution=[(0, 20, -42)],
        space_stars=[(0, 0.3), (0, 0.6)],
    ),
    dict(
        title="Off Switch",
        hint="The blue world pulls you off course. Flip the switch first",
        bodies=[body(0, 0, 2.0, GREEN), body(7.5, -1.5, 1.7, BLUE, density=6.0),
                body(15, 2, 2.0, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=13, power=8.0, turns=False)],
        switches=[dict(body=0, deg=140, target=1)],
        flips=[(0, 0)],
        walk_stars=[(0, 230)],
        solution=[(0, 0)],
        space_stars=[(0, 0.3), (0, 0.65)],
    ),
    dict(
        title="Thin Ice",
        hint="Ice is slippery. Ease onto the launcher",
        bodies=[body(0, 0, 2.0, ORANGE), body(6.5, 2.5, 2.2, ICE, ice=True),
                body(18, -4, 2.0, HOME)],
        start=(0, 270),
        home=2,
        launchers=[dict(body=0, deg=20, power=5.0),
                   dict(body=1, deg=-40, power=8.0)],
        walk_stars=[(1, 110)],
        solution=[(0, 0), (1, -17)],
        space_stars=[(0, 0.5), (1, 0.5)],
    ),
    dict(
        title="Spare Part",
        hint="This launcher has no power. Jump over to the little world for a battery",
        bodies=[body(0, 0, 2.2, GREEN), body(4.4, -3.6, 1.0, ORANGE), body(13, 3, 2.0, HOME)],
        start=(0, 100),
        home=2,
        launchers=[dict(body=0, deg=35, power=8.0, dead=True)],
        batteries=[(1, -60, 0)],
        walk_stars=[(0, 200)],
        solution=[(0, 30)],
        space_stars=[(0, 0.35), (0, 0.7)],
    ),
    dict(
        title="Stranded",
        hint="Someone is stranded on the crystal world. Pick them up on the way home",
        bodies=[body(0, 0, 2.0, GREEN), body(8, 1.5, 1.8, PURPLE), body(9, 11, 2.0, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=10, power=6.5),
                   dict(body=1, deg=70, power=8.0)],
        friends=[(1, 250, 1)],
        walk_stars=[(1, 330)],
        solution=[(0, 0), (1, -20)],
        space_stars=[(0, 0.5), (1, 0.5)],
    ),
    dict(
        title="Wrong Way",
        hint="The launcher faces away from home. Trust the pull",
        bodies=[body(0, 0, 1.4, GREEN), body(0, 8, 3.0, HOME, density=2.0)],
        start=(0, 60),
        home=1,
        launchers=[dict(body=0, deg=-90, power=5.0)],
        walk_stars=[(0, 180)],
        solution=[(0, 50)],
        space_stars=[(0, 0.3), (0, 0.65)],
    ),
    dict(
        title="Boomerang",
        hint="Home is just below. The way there goes out and back round",
        bodies=[body(0, 0, 2.0, GREEN), body(10, 0, 2.4, BLUE, density=3.0),
                body(0.5, -6.5, 1.5, HOME)],
        start=(0, 110),
        home=2,
        launchers=[dict(body=0, deg=20, power=7.5)],
        walk_stars=[(0, 200)],
        solution=[(0, -30)],
        space_stars=[(0, 0.35), (0, 0.7)],
    ),
    dict(
        title="S-Bend",
        hint="Two heavy worlds. Weave between them",
        bodies=[body(0, 0, 1.8, GREEN), body(7, 3, 1.8, BLUE, density=3.0),
                body(14, -3, 1.8, ORANGE, density=3.0), body(20, 3, 1.3, HOME)],
        start=(0, 90),
        home=3,
        launchers=[dict(body=0, deg=20, power=7.0)],
        walk_stars=[(0, 220)],
        solution=[(0, 58)],
        space_stars=[(0, 0.35), (0, 0.5)],
    ),
    dict(
        title="Long Way Round",
        hint="Home hides under the big world. Go over the top and round",
        bodies=[body(0, 0, 1.8, GREEN), body(9, 0, 2.6, PURPLE, density=3.0),
                body(9, -4.2, 1.0, HOME)],
        start=(0, 120),
        home=2,
        launchers=[dict(body=0, deg=60, power=7.0)],
        walk_stars=[(0, 230)],
        solution=[(0, -20)],
        space_stars=[(0, 0.3), (0, 0.7)],
    ),
    dict(
        title="Between Fires",
        hint="Two suns, and one narrow way between them",
        bodies=[body(0, 0, 2.0, GREEN), body(8, 3.2, 1.3, SUN, density=3.0, sun=True),
                body(8, -3.2, 1.3, SUN, density=3.0, sun=True), body(16, 0, 1.8, HOME)],
        start=(0, 120),
        home=3,
        launchers=[dict(body=0, deg=25, power=8.0)],
        walk_stars=[(0, 220)],
        solution=[(0, 44)],
        space_stars=[(0, 0.3), (0, 0.65)],
    ),
    dict(
        title="Escape",
        hint="This world is heavy. Hold E until you can break free",
        bodies=[body(0, 0, 1.6, ORANGE, density=5.0), body(16, 4, 2.0, HOME)],
        start=(0, 110),
        home=1,
        launchers=[dict(body=0, deg=20, power=6.0, min_power=5.0, max_power=12.0)],
        walk_stars=[(0, 220)],
        solution=[(0, 6, 100)],
        space_stars=[(0, 0.3), (0, 0.65)],
    ),
    dict(
        title="Big Gulp",
        hint="Big Gulp swallowed your home! Land on its sore spots",
        # A boss: a hollow creature with home inside and its mouth shut. Each
        # sore spot hit turns it a quarter round, bringing the next one into
        # reach; after the third its mouth opens, facing Pip.
        bodies=[body(0, 0, 2.0, GREEN),
                body(12.0, 0, 4.0, PURPLE, hollow=True, door=255, door_width=70,
                     spots=[180, 45, 320], turn=90),
                body(12.0, 0, 1.5, HOME)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=0, power=5.0)],
        needs_flips=True,
        walk_stars=[(0, 100), (0, 250)],
        solution=[(0, 0), (0, -54), (0, -49), (0, -8)],
        hits={0: 0, 1: 1, 2: 2},
        space_stars=[(3, 0.45)],
    ),
    dict(
        title="Minefield",
        hint="These rocks sit still. Find the one way through",
        bodies=[body(0, 0, 1.8, GREEN), body(10, 1, 2.2, BLUE, density=3.0),
                body(6, -7, 1.6, HOME)],
        belts=[belt(10, 1, 6.0, 0.0, 25, [10, 11, 19, 20], size=0.4)],
        start=(0, 120),
        home=2,
        launchers=[dict(body=0, deg=40, power=6.5)],
        walk_stars=[(0, 220)],
        solution=[(0, -7)],
        space_stars=[(0, 0.3), (0, 0.6)],
    ),
    dict(
        title="On Switch",
        hint="This time you need the blue world's pull. Switch it on",
        bodies=[body(0, 0, 1.8, GREEN), body(9, 0, 2.2, BLUE, density=4.0, off=True),
                body(6, -7, 1.6, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=50, power=6.5)],
        switches=[dict(body=0, deg=150, target=1)],
        flips=[(0, 0)],
        walk_stars=[(0, 230)],
        solution=[(0, 0)],
        space_stars=[(0, 0.3), (0, 0.65)],
    ),
    dict(
        title="Both Ways",
        hint="The blue world's pull helps you once, then gets in the way",
        bodies=[body(0, 0, 1.8, GREEN), body(9, 0, 2.2, BLUE, density=4.0),
                body(6, -7, 1.6, ORANGE), body(17, -3, 1.6, HOME)],
        start=(0, 90),
        home=3,
        launchers=[dict(body=0, deg=50, power=6.5),
                   dict(body=2, deg=20, power=6.0)],
        switches=[dict(body=2, deg=160, target=1)],
        flips=[(0, 1)],
        walk_stars=[(2, 250)],
        solution=[(0, 0), (1, 2)],
        space_stars=[(0, 0.5), (1, 0.5)],
    ),
    dict(
        title="Bring a Spare",
        hint="The launcher over there is dead. Take this battery with you",
        bodies=[body(0, 0, 2.0, GREEN), body(8, -3, 1.8, ORANGE), body(16, 2, 2.0, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=-10, power=6.5),
                   dict(body=1, deg=30, power=7.5, dead=True)],
        batteries=[(0, 200, 0)],
        walk_stars=[(1, 250)],
        solution=[(0, 20), (1, 0)],
        space_stars=[(0, 0.5), (1, 0.5)],
    ),
    dict(
        title="Detour",
        hint="Someone is waiting up on the blue world. Home can wait",
        bodies=[body(0, 0, 2.0, GREEN), body(7, 6, 1.6, TEAL), body(15, 0, 2.0, HOME),
                body(7.5, -1, 1.4, GREY, density=3.0)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=40, power=7.0),
                   dict(body=1, deg=-30, power=7.0)],
        friends=[(1, 120, 1)],
        walk_stars=[(1, 60)],
        solution=[(0, -14), (1, -5)],
        space_stars=[(0, 0.5), (1, 0.5)],
    ),
    dict(
        title="Stuck Together",
        hint="They are stuck because their launcher is dead. Bring a battery",
        bodies=[body(0, 0, 2.0, GREEN), body(9, 4, 1.8, PURPLE), body(10, -6, 2.0, HOME),
                body(12, -0.5, 1.6, BLUE, density=3.0)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=20, power=7.0),
                   dict(body=1, deg=0, power=6.0, dead=True)],
        batteries=[(0, 230, 0)],
        friends=[(1, 130, 1)],
        walk_stars=[(1, 200)],
        solution=[(0, -15), (1, 17)],
        space_stars=[(0, 0.5), (1, 0.5)],
    ),
    dict(
        title="Round Trip",
        hint="Two friends on two worlds. Collect them both",
        bodies=[body(0, 0, 1.8, GREEN), body(6, 5, 1.4, TEAL), body(12, 0, 1.4, ORANGE),
                body(18, 5, 1.8, HOME)],
        start=(0, 90),
        home=3,
        launchers=[dict(body=0, deg=50, power=6.5),
                   dict(body=1, deg=-40, power=6.5),
                   dict(body=2, deg=50, power=6.5)],
        friends=[(1, 120, 1), (2, 250, 2)],
        walk_stars=[(0, 220)],
        solution=[(0, 16), (1, 0), (2, 19)],
        space_stars=[(0, 0.5), (2, 0.5)],
    ),
    dict(
        title="Excuse Me",
        hint="That grey world is in the way. Hop over: maybe it can be moved",
        bodies=[body(0, 0, 2.2, GREEN), body(5.6, 0, 1.9, GREY, slide=(5.6, -5.2)),
                body(15.5, 0.8, 2.0, HOME)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=0, power=8.0)],
        switches=[dict(body=1, deg=60, target=1, moves=True)],
        flips=[(0, 0)],
        needs_flips=True,
        walk_stars=[(0, 100), (0, 230)],
        solution=[(0, -14)],
        space_stars=[(0, 0.55)],
    ),
    dict(
        title="Bend It",
        hint="This launcher cannot turn. Move the blue world to bend its path",
        bodies=[body(0, 0, 2.2, GREEN), body(9.5, 3.5, 1.5, BLUE, density=2.0, slide=(3.0, 6.0)),
                body(7.0, 12.0, 1.6, HOME)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=90, power=8.0, turns=False)],
        switches=[dict(body=0, deg=200, target=1, moves=True)],
        flips=[(0, 0)],
        needs_flips=True,
        walk_stars=[(0, 270), (0, 30)],
        solution=[(0, 0)],
        space_stars=[(0, 0.6)],
    ),
    dict(
        title="Bridge",
        hint="Too far to jump. Bring a world over to hop across",
        bodies=[body(0, 0, 2.0, GREEN), body(4.6, -7.5, 1.2, GREY, slide=(4.6, 0.3)),
                body(9.2, 0, 1.8, ORANGE), body(16.0, 5.0, 1.8, HOME)],
        start=(0, 90),
        home=3,
        launchers=[dict(body=2, deg=60, power=8.0)],
        switches=[dict(body=0, deg=150, target=1, moves=True)],
        flips=[(0, 0)],
        walk_stars=[(0, 220), (2, 110)],
        solution=[(0, 40)],
        space_stars=[(0, 0.5)],
    ),
    dict(
        title="Ride Along",
        hint="This lever is on your own world. Hold on tight",
        bodies=[body(0, 0, 1.8, GREEN, slide=(5.5, 7.0)), body(10.0, 9.0, 1.8, ORANGE),
                body(13.0, -2.0, 1.8, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=1, deg=-60, power=8.0)],
        switches=[dict(body=0, deg=60, target=0, moves=True)],
        flips=[(0, 0)],
        walk_stars=[(1, 150), (1, 60)],
        solution=[(0, 9)],
        space_stars=[(0, 0.5)],
    ),
    dict(
        title="Not Yet",
        hint="Your launcher only fires straight up. The blue world matters. For now",
        bodies=[body(0, 0, 2.2, GREEN), body(2.5, 6.0, 1.5, BLUE, density=2.0, slide=(-0.7, 10.4)),
                body(7.0, 12.0, 1.6, ORANGE), body(-5.6, 8.6, 1.8, HOME)],
        start=(0, 150),
        home=3,
        launchers=[dict(body=0, deg=90, power=8.0, turns=False),
                   dict(body=2, deg=270, power=8.0)],
        # The same world from either end: pulled too soon, the first shot is lost.
        switches=[dict(body=0, deg=210, target=1, moves=True),
                  dict(body=2, deg=20, target=1, moves=True)],
        flips=[(1, 1)],
        needs_flips=True,
        walk_stars=[(0, 300), (2, 90)],
        solution=[(0, 0), (1, 89)],
        space_stars=[(0, 0.5), (1, 0.4)],
    ),
    dict(
        title="Come Here",
        hint="Home is far away, and this rocket points the wrong way. Hmm",
        bodies=[body(0, 0, 2.0, GREEN), body(16.0, 3.0, 1.8, HOME, slide=(5.3, 1.0))],
        start=(0, 90),
        home=1,
        launchers=[dict(body=0, deg=180, power=8.0, turns=False)],
        switches=[dict(body=0, deg=135, target=1, moves=True)],
        walk_stars=[(0, 260), (0, 70, 1.4), (0, 200)],
        walk_steps=[("on", 0, 260), "wait:0.4", ("on", 0, 200), "wait:0.4", ("on", 0, 135), "wait:0.4", "key:Space",
                    "wait:1.8", ("on", 0, 70), "wait:0.4", "key:Space", "wait:0.9",
                    ("on", 0, 15), "wait:0.4", "hold:D", "key:Space", "wait:1.0", "release:D",
                    "wait:0.4"],
        solution=[],
        space_stars=[],
    ),
    dict(
        title="Sunny Side",
        hint="Someone put a sun on a track. Why not use it?",
        bodies=[body(0, 0, 2.0, GREEN), body(9.5, 8.0, 1.6, SUN, sun=True, density=4.0,
                                              slide=(-4.5, 7.0)),
                body(-6.0, -6.0, 1.8, HOME)],
        start=(0, 200),
        home=2,
        launchers=[dict(body=0, deg=90, power=7.0, turns=False)],
        switches=[dict(body=0, deg=300, target=1, moves=True)],
        flips=[(0, 0)],
        needs_flips=True,
        walk_stars=[(0, 150), (0, 30)],
        solution=[(0, 0)],
        space_stars=[(0, 0.45)],
    ),
    dict(
        title="Switcheroo",
        hint="This launcher only fires straight up, and up is the sun",
        bodies=[body(0, 0, 2.0, GREEN),
                body(0, 8.5, 1.4, SUN, sun=True, density=3.0, slide=(9.0, 3.5), swing=-0.2),
                body(9.0, 3.5, 1.8, HOME, slide=(0, 8.5), swing=-0.2)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=90, power=8.0, turns=False)],
        # One lever, two planets: they trade places.
        switches=[dict(body=0, deg=210, target=1, also=2, moves=True)],
        flips=[(0, 0)],
        needs_flips=True,
        walk_stars=[(0, 300), (0, 30)],
        solution=[(0, 0)],
        space_stars=[(0, 0.5)],
    ),
    dict(
        title="Trading Places",
        hint="Home is just under your feet. Well, under your whole world",
        bodies=[body(0, 0, 2.0, GREEN, slide=(-0.4, -9.4), swing=0.35),
                body(7.6, -2.4, 1.4, BLUE, density=2.5),
                body(-0.4, -9.4, 1.8, HOME, slide=(0, 0), swing=0.35)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=90, power=8.5)],
        switches=[dict(body=0, deg=30, target=0, also=2, moves=True)],
        flips=[(0, 0)],
        needs_flips=True,
        # Both worlds Pip can stand on move, so every star is out in space.
        walk_stars=[],
        solution=[(0, 0)],
        space_stars=[(0, 0.25), (0, 0.5), (0, 0.75)],
    ),
    dict(
        title="Doorbell",
        hint="This launcher only fires at the pink button. Ring it and see",
        bodies=[body(0, 0, 2.2, GREEN), body(-8.5, 3.0, 1.5, BLUE, density=2.0, slide=(2.5, 5.0)),
                body(7.0, 14.0, 1.8, HOME), body(0, 9.5, 1.3, PURPLE)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=90, power=8.0, turns=False)],
        # The same shot twice: the first rings the bell, which moves the blue
        # world into the second one's way.
        switches=[dict(body=3, deg=270, target=1, moves=True, button=True)],
        rings={0: 3},
        needs_flips=True,
        walk_stars=[(0, 30), (0, 230)],
        solution=[(0, 0), (0, 0)],
        space_stars=[(1, 0.6)],
    ),
    dict(
        title="Ding Dong",
        hint="The blue world drags you in. It has a button. Ring it",
        bodies=[body(0, 0, 2.0, GREEN), body(7.5, -1.5, 1.7, BLUE, density=6.0),
                body(15, 2, 2.0, HOME)],
        start=(0, 90),
        home=2,
        launchers=[dict(body=0, deg=13, power=8.0, turns=False)],
        # The heavy world's own button turns its pull off.
        switches=[dict(body=1, deg=160, target=1, button=True)],
        rings={0: 1},
        needs_flips=True,
        walk_stars=[(0, 230), (0, 120)],
        solution=[(0, 0), (0, 0)],
        space_stars=[(1, 0.65)],
    ),
    dict(
        title="Knock Knock",
        hint="Who's there? Keep knocking",
        bodies=[body(0, 0, 2.0, GREEN),
                body(0, 6.5, 1.2, PURPLE, slide=(-6.5, 5.0), swing=0.15),
                body(0, 11.5, 1.2, PURPLE, slide=(8.0, 15.0), swing=0.25),
                body(8.0, 15.0, 1.6, HOME, slide=(0, 11.5), swing=0.25)],
        start=(0, 150),
        home=3,
        launchers=[dict(body=0, deg=90, power=8.0, turns=False)],
        # Each knock moves the world it lands on out of the way; the second
        # swaps its world for home.
        switches=[dict(body=1, deg=270, target=1, moves=True, button=True),
                  dict(body=2, deg=270, target=2, also=3, moves=True, button=True)],
        rings={0: 1, 1: 2},
        needs_flips=True,
        walk_stars=[(0, 200), (0, 330), (0, 30)],
        solution=[(0, 0), (0, 0), (0, 0)],
        space_stars=[],
    ),
    dict(
        title="Ship in a Bottle",
        hint="You are inside a hollow world. There is a door",
        bodies=[body(0, 0, 4.5, PURPLE, hollow=True, door=20, door_width=60),
                body(0, 0, 1.3, GREEN), body(13.0, -2.0, 2.0, HOME)],
        start=(1, 150),
        home=2,
        launchers=[dict(body=1, deg=30, power=9.0)],
        walk_stars=[(1, 270)],
        solution=[(0, 40)],
        space_stars=[(0, 0.4), (0, 0.7)],
    ),
    dict(
        title="Mail Slot",
        hint="Home is inside that shell. Drop in through the hatch",
        bodies=[body(0, 0, 2.0, GREEN), body(11.0, 0, 4.0, PURPLE, hollow=True, door=135,
                                              door_width=60),
                body(11.0, 0, 1.3, HOME)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=30, power=8.0)],
        walk_stars=[(0, 100), (0, 250)],
        solution=[(0, 33)],
        space_stars=[(0, 0.5)],
    ),
    dict(
        title="Inside Job",
        hint="The button is in the bottle",
        bodies=[body(0, 0, 2.0, GREEN), body(11.0, 0, 4.0, PURPLE, hollow=True, door=135,
                                              door_width=60),
                body(11.0, 0, 1.3, ORANGE), body(-5.0, -9.7, 1.8, HOME),
                body(-3.0, -4.4, 1.8, GREY, slide=(-10.0, -6.2))],
        start=(0, 150),
        home=3,
        launchers=[dict(body=0, deg=30, power=8.0)],
        switches=[dict(body=2, deg=90, target=4, moves=True, button=True)],
        rings={0: 2},
        needs_flips=True,
        walk_stars=[(0, 100), (0, 250)],
        solution=[(0, 33), (0, -14)],
        space_stars=[(1, 0.5)],
    ),
    dict(
        title="Nesting Dolls",
        hint="A world in a world in a world. Home is the little one",
        bodies=[body(0, 0, 2.0, GREEN),
                body(13.0, 0, 6.0, PURPLE, hollow=True, door=150, door_width=50),
                body(13.0, 0, 3.0, TEAL, hollow=True, door=180, door_width=70),
                body(13.0, 0, 1.0, HOME)],
        start=(0, 150),
        home=3,
        launchers=[dict(body=0, deg=30, power=8.0)],
        walk_stars=[(0, 100), (0, 250)],
        solution=[(0, 40)],
        space_stars=[(0, 0.3)],
    ),
    dict(
        title="Turntable",
        hint="The teal world turns while you fly. Its arrow shows where it will point",
        bodies=[body(0, 0, 2.0, GREEN), body(8.8, -1.0, 1.8, TEAL, spin=-1.0),
                body(8.7, -9.3, 1.8, HOME)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=45, power=8.0),
                   dict(body=1, deg=330, power=8.0, turns=False)],
        needs_flips=True,
        walk_stars=[(0, 250)],
        solution=[(0, 63), (1, 0)],
        space_stars=[(0, 0.5), (1, 0.5)],
    ),
    dict(
        title="Waiting Room",
        hint="Rocks only move while you fly. No way through yet. Stop off somewhere first",
        bodies=[body(0, 0, 2.0, GREEN), body(4.4, 9.4, 1.6, ORANGE),
                body(12.2, 2.3, 1.6, HOME)],
        belts=[belt(12.2, 2.3, 3.4, 0.35, 16, [0, 1], phase=0.875, size=0.45)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=45, power=8.0), dict(body=1, deg=0, power=8.0)],
        needs_flips=True,
        walk_stars=[(0, 250), (1, 120)],
        solution=[(0, -37), (1, 48)],
        space_stars=[(1, 0.5)],
    ),
    dict(
        title="Shark!",
        hint="A space shark! It chases rockets. Give it a wide berth",
        bodies=[body(0, 0, 2.0, GREEN), body(14.0, 0, 2.0, HOME)],
        shark=(7.0, 2.5),
        start=(0, 150),
        home=1,
        launchers=[dict(body=0, deg=0, power=8.0)],
        walk_stars=[(0, 90), (0, 250)],
        solution=[(0, 8)],
        space_stars=[(0, 0.5)],
    ),
    dict(
        title="Lure",
        hint="The shark guards home. Lead it away first",
        bodies=[body(0, 0, 2.0, GREEN), body(1.1, 9.6, 1.6, ORANGE),
                body(14.0, 0, 2.0, HOME)],
        shark=(7.6, 6.4),
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=120, power=8.0), dict(body=1, deg=0, power=8.0)],
        needs_flips=True,
        walk_stars=[(0, 250), (1, 120)],
        solution=[(0, 58), (1, 40)],
        space_stars=[(1, 0.5)],
    ),
    dict(
        title="Last Bus",
        hint="Home leaves in 15 seconds! Grab what you can and go",
        bodies=[body(0, 0, 2.0, GREEN), body(13.0, 1.0, 2.0, HOME)],
        start=(0, 150),
        home=1,
        rush=15,
        launchers=[dict(body=0, deg=10, power=8.0)],
        walk_stars=[(0, 90), (0, 250)],
        solution=[(0, 0)],
        space_stars=[(0, 0.5)],
    ),
    dict(
        title="Hop To It",
        hint="Three hops in 25 seconds. Or is there a shortcut?",
        bodies=[body(0, 0, 1.8, GREEN), body(6, 5, 1.4, TEAL), body(12, 0, 1.4, ORANGE),
                body(18, 5, 1.8, HOME)],
        start=(0, 90),
        home=3,
        rush=25,
        launchers=[dict(body=0, deg=50, power=6.5),
                   dict(body=1, deg=-40, power=6.5),
                   dict(body=2, deg=50, power=6.5)],
        walk_stars=[(0, 220)],
        solution=[(0, 16), (1, 0), (2, 19)],
        space_stars=[(0, 0.5), (2, 0.5)],
    ),
    dict(
        title="Tick Tock",
        hint="Two hops, fourteen seconds. Loop through the clock for five more",
        bodies=[body(0, 0, 2.0, GREEN), body(6.5, -2.5, 2.2, ORANGE), body(18, 4, 2.0, HOME)],
        start=(0, 90),
        home=2,
        rush=14,
        launchers=[dict(body=0, deg=-20, power=5.0),
                   dict(body=1, deg=40, power=8.0)],
        walk_stars=[],
        solution=[(0, 85), (1, 17)],
        space_stars=[(1, 0.5)],
        clocks=[(0, 0.5)],
    ),
    dict(
        title="Express",
        hint="Move the grey world, then go. Twenty seconds!",
        bodies=[body(0, 0, 2.2, GREEN), body(5.6, 0, 1.9, GREY, slide=(5.6, -5.2)),
                body(15.5, 0.8, 2.0, HOME)],
        start=(0, 150),
        home=2,
        rush=20,
        launchers=[dict(body=0, deg=0, power=8.0)],
        switches=[dict(body=1, deg=60, target=1, moves=True)],
        flips=[(0, 0)],
        needs_flips=True,
        walk_stars=[(0, 100)],
        solution=[(0, -14)],
        space_stars=[(0, 0.55)],
    ),
    dict(
        title="Shortcut",
        hint="Too weak to leave this world. Find another way out",
        bodies=[body(0, 0, 2.0, GREEN), body(23.0, 3.2, 2.0, HOME)],
        start=(0, 150),
        home=1,
        # Far too slow to escape: every shot falls back, unless it falls
        # into the wormhole first.
        wormholes=[((1.4, 4.5), (19.7, 1.9))],
        needs_wormhole=True,
        launchers=[dict(body=0, deg=90, power=4.7)],
        walk_stars=[(0, 200), (0, 330)],
        solution=[(0, 44)],
        space_stars=[(0, 0.8)],
    ),
    dict(
        title="Event Horizon",
        hint="A black hole! Tiny, but it pulls like mad. Don't fall in",
        bodies=[body(0, 0, 2.0, GREEN), body(9.0, 0, 0.6, HOLE, hole=True, density=40.0),
                body(15.0, 6.0, 1.8, HOME)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=0, power=8.0)],
        walk_stars=[(0, 100)],
        solution=[(0, 58)],
        space_stars=[(0, 0.5)],
    ),
    dict(
        title="Hairpin",
        hint="Home is behind you. Let the black hole turn you round",
        bodies=[body(0, 0, 2.0, GREEN), body(8.7, -0.7, 0.6, HOLE, hole=True, density=30.0),
                body(3.2, -8.8, 1.8, HOME)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=0, power=7.5)],
        walk_stars=[(0, 120)],
        solution=[(0, -47)],
        space_stars=[(0, 0.4), (0, 0.75)],
    ),
    dict(
        title="Spaghetti Junction",
        hint="Into the wormhole, past the black hole, and home. Simple!",
        bodies=[body(0, 0, 2.0, GREEN), body(23.7, -4.8, 0.6, HOLE, hole=True, density=22.0),
                body(28.9, -8.9, 1.8, HOME)],
        start=(0, 150),
        home=2,
        wormholes=[((1.4, 4.5), (18.3, -3.7))],
        needs_wormhole=True,
        launchers=[dict(body=0, deg=90, power=4.7)],
        walk_stars=[(0, 260)],
        solution=[(0, 31)],
        space_stars=[(0, 0.3)],
    ),
    dict(
        title="Peekaboo",
        hint="It keeps its sore spots turned away from you. Go round the back",
        # A boss with every sore spot on its far side, which no shot from the
        # start can reach; the wormhole comes out behind it. Each hit turns it
        # a little further, bringing the next spot round to where the last
        # one was, and after the third its mouth is at the back too.
        bodies=[body(0, 0, 2.0, GREEN),
                body(13.0, 0, 4.0, PURPLE, hollow=True, door=270, door_width=40,
                     spots=[15, 340, 305], turn=35),
                body(13.0, 0, 1.5, HOME)],
        start=(0, 100),
        home=2,
        wormholes=[((-5.0, 2.0), (21.0, 0.0))],
        launchers=[dict(body=0, deg=160, power=7.0)],
        needs_flips=True,
        walk_stars=[(0, 40), (0, 260)],
        solution=[(0, 1), (0, 1), (0, 1), (0, -5)],
        hits={0: 0, 1: 1, 2: 2},
        space_stars=[(3, 0.3)],
    ),
    dict(
        title="Trampoline",
        hint="Bouncy worlds bounce rockets off. This launcher only points up: Q and E for power",
        bodies=[body(0, 0, 2.0, GREEN), body(-1.2, 6.0, 1.4, BOUNCY, bouncy=True),
                body(12.0, 0, 2.0, HOME)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=90, turns=False, min_power=4.0, power=7.0, max_power=10.0)],
        needs_bounce=True,
        walk_stars=[(0, 200), (0, 330)],
        solution=[(0, 0, 6)],
        space_stars=[(0, 0.6)],
    ),
    dict(
        title="Boing!",
        hint="Same again, but trickier. Find the power that bounces you home",
        bodies=[body(0, 0, 2.0, GREEN), body(-1.6, 6.0, 1.4, BOUNCY, bouncy=True),
                body(10.0, 4.0, 2.0, HOME)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=90, turns=False, min_power=4.0, power=7.0, max_power=10.0)],
        needs_bounce=True,
        walk_stars=[(0, 30)],
        solution=[(0, 0, -34)],
        space_stars=[(0, 0.7)],
    ),
    dict(
        title="Force Field",
        hint="That pink world pushes rockets away. Switch it off from the teal world",
        bodies=[body(0, 0, 2.0, GREEN), body(11.0, 2.0, 1.6, REPEL, density=-3.0),
                body(16.0, 0, 2.2, HOME), body(5.0, 8.0, 1.5, TEAL)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=60, power=6.5), dict(body=3, deg=-20, power=6.5)],
        switches=[dict(body=3, deg=120, target=1)],
        flips=[(0, 1)],
        needs_flips=True,
        walk_stars=[(0, 220), (3, 60)],
        solution=[(0, 12), (1, 5)],
        space_stars=[(1, 0.5)],
    ),
    dict(
        title="Bouncer",
        hint="Bouncer won't let you in! Rockets bounce off it, except on its sore spots",
        # Big Gulp's rubbery cousin: the same three hits, but a miss bounces
        # off it, and may well come straight back.
        bodies=[body(0, 0, 2.0, GREEN),
                body(12.0, 0, 4.0, BOUNCY, hollow=True, bouncy=True, door=255, door_width=70,
                     spots=[180, 45, 320], turn=90),
                body(12.0, 0, 1.5, HOME)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=0, power=5.0)],
        needs_flips=True,
        walk_stars=[(0, 100), (0, 250)],
        solution=[(0, 0), (0, -54), (0, -48), (0, -8)],
        hits={0: 0, 1: 1, 2: 2},
        space_stars=[(3, 0.45)],
    ),
    dict(
        title="Kickback",
        hint="Your world is in the way. Hop off it, and the kick will shove it aside",
        bodies=[body(0, 0, 2.4, GREEN, slide=(-7, -3), recoil=True), body(0, 10, 1.6, ORANGE),
                body(0, -10, 1.4, HOME)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=90, power=7.0), dict(body=1, deg=-90, power=5.0)],
        needs_flips=True,
        walk_stars=[(1, 30), (1, 150)],
        solution=[(0, 0), (1, -32)],
        space_stars=[(0, 0.5)],
    ),
    dict(
        title="Push Off",
        hint="This launcher cannot turn. Push the blue world into place by leaving it",
        bodies=[body(0, 0, 2.0, GREEN), body(-6, -7, 1.4, BLUE, density=2.0, slide=(6, 3),
                                             swing=-0.3, recoil=True),
                body(12, 5, 1.6, HOME)],
        start=(1, 90),
        home=2,
        launchers=[dict(body=1, deg=60, power=6.0), dict(body=0, deg=0, power=7.0, turns=False)],
        needs_flips=True,
        walk_stars=[(0, 120), (0, 240)],
        solution=[(0, 10), (1, 0)],
        space_stars=[(0, 0.5)],
    ),
    dict(
        title="Ping Pong",
        hint="Both worlds kick back. Bounce between them until the way home is clear",
        bodies=[body(0, 0, 1.8, GREEN, slide=(0, -8), recoil=True),
                body(8, 0, 2.6, ORANGE, slide=(4, 6), recoil=True), body(15.4, 6.0, 1.6, HOME)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=0, power=5.0), dict(body=1, deg=240, power=7.5),
                   dict(body=0, deg=20, power=5.0)],
        needs_flips=True,
        walk_stars=[],
        solution=[(0, 0), (1, 24), (2, 18)],
        space_stars=[(0, 0.5), (1, 0.5), (2, 0.5)],
    ),
    dict(
        title="Flinch",
        hint="Flinch has home inside! Every hit makes it jump away along its track",
        # A boss on a track: each sore spot hit kicks it to the other end,
        # home and all, so every shot needs a new aim.
        bodies=[body(0, 0, 2.0, GREEN),
                body(12.0, 0, 4.0, PURPLE, hollow=True, door=180, door_width=60,
                     spots=[180, 135, 225], slide=(14, 8), rider=2),
                body(12.0, 0, 1.5, HOME, slide=(14, 8), ridden=True)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=0, power=5.0)],
        needs_flips=True,
        walk_stars=[(0, 100), (0, 250)],
        solution=[(0, 0), (0, -81), (0, 53), (0, -48)],
        hits={0: 0, 1: 1, 2: 2},
        space_stars=[(3, 0.45)],
    ),
    dict(
        title="Tailwind",
        hint="Your launcher is too weak to get home. Catch the solar wind",
        bodies=[body(0, 0, 2.0, GREEN), body(16, 0, 1.8, HOME)],
        start=(0, 150),
        home=1,
        launchers=[dict(body=0, deg=0, power=3.5)],
        winds=[(7, 0, 4.0, 3, 0)],
        needs_wind=True,
        walk_stars=[(0, 100), (0, 250)],
        solution=[(0, 0)],
        space_stars=[(0, 0.5)],
    ),
    dict(
        title="Crosswind",
        hint="This launcher cannot turn, and the sun is in the way. Let the wind carry you round",
        bodies=[body(0, 0, 2.0, GREEN), body(10, 0, 1.6, SUN, sun=True), body(18, 8, 1.6, HOME)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=0, power=6.0, min_power=4.0, max_power=9.0, turns=False)],
        winds=[(5, 0, 2.5, 0, 5)],
        needs_wind=True,
        walk_stars=[(0, 100), (0, 250)],
        solution=[(0, 0, -15)],
        space_stars=[(0, 0.6)],
    ),
    dict(
        title="Headwind",
        hint="A gale blows back at you. Find another way round",
        bodies=[body(0, 0, 2.0, GREEN), body(8, 8, 1.4, ORANGE), body(16, 0, 1.8, HOME)],
        start=(0, 150),
        home=2,
        launchers=[dict(body=0, deg=0, power=5.0), dict(body=1, deg=-45, power=4.0)],
        winds=[(8, 0, 4.0, -9, 0)],
        walk_stars=[(0, 200), (1, 90)],
        solution=[(0, -62), (1, -26)],
        space_stars=[(1, 0.5)],
    ),
    dict(
        id=68, title="Shift the Sky",
        hint="Throw the lever to bring the blue world closer to the rocket's path",
        bodies=[body(0, 0, 2.2, GREEN),
                body(-9, 4, 1.65, BLUE, density=2.0, slide=(-3.2, 6.0)),
                body(-7.5, 12.5, 1.8, HOME)],
        start=(0, 0),
        home=2,
        launchers=[dict(body=0, deg=90, power=8.0, turns=False)],
        switches=[dict(body=0, deg=34, target=1, moves=True)],
        flips=[(0, 0)],
        needs_flips=True,
        walk_stars=[(0, 53)],
        solution=[(0, 0)],
        space_stars=[(0, 0.23), (0, 0.75)],
    ),
    dict(
        id=69, title="Home at Last",
        hint="Ride the wind to the amber world. One last friend is waiting there",
        bodies=[body(0, 0, 2.0, GREEN), body(16, 0, 2.2, ORANGE),
                body(16, 8, 1.5, BLUE, density=2.0, slide=(19, 6)),
                body(23, 12, 1.6, HOME)],
        start=(0, 35),
        home=3,
        launchers=[dict(body=0, deg=0, power=3.5, turns=False),
                   dict(body=1, deg=90, power=8.0, turns=False)],
        switches=[dict(body=2, deg=-90, target=2, moves=True, button=True)],
        rings={1: 2},
        winds=[(7, 0, 4.0, 3, 0)],
        needs_wind=True,
        wind_target=1,
        needs_flips=True,
        friends=[(1, 135, 1)],
        walk_stars=[(0, 65), (1, 155)],
        solution=[(0, 0), (1, 0), (1, 0)],
        space_stars=[(2, 0.65)],
        homecoming=True,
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
        "Small Steps", "First Flight", "In the Way", "Stepping Stones", "Shift the Sky", "Wrong Way",
        "Slingshot", "Boomerang", "S-Bend", "Long Way Round", "Sun Dance",
        "Between Fires", "Moving Target", "More Power", "Escape", "Easy Does It"],
     dict(space=(0.05, 0.04, 0.12),
          nebulae=[(0.5, 0.3, 0.9), (0.2, 0.5, 0.9), (0.9, 0.3, 0.6), (0.2, 0.8, 0.7)],
          galaxies=(0.85, 0.8, 1.0), looks={})),
    ("Moving Day", (1.0, 0.8, 0.35), [
        "Excuse Me", "Bend It", "Bridge", "Come Here", "Ride Along", "Switcheroo",
        "Trading Places", "Not Yet", "Sunny Side"],
     dict(space=(0.08, 0.05, 0.04),
          nebulae=[(0.9, 0.6, 0.2), (0.8, 0.4, 0.2), (0.6, 0.7, 0.35)],
          galaxies=(1.0, 0.88, 0.65), looks={"meadow": ORANGE, "ocean": GREY})),
    ("Odd Worlds", (0.5, 0.9, 1.0), [
        "Off Switch", "On Switch", "Both Ways", "Doorbell", "Ding Dong", "Knock Knock", "Thin Ice"],
     dict(space=(0.02, 0.06, 0.09),
          nebulae=[(0.2, 0.9, 0.7), (0.2, 0.6, 0.95), (0.4, 0.95, 0.5)],
          galaxies=(0.7, 1.0, 0.95), looks={"meadow": TEAL, "desert": PURPLE})),
    ("Lost & Found", (0.8, 0.6, 1.0), [
        "Spare Part", "Bring a Spare", "Stranded", "Detour", "Stuck Together",
        "Round Trip"],
     dict(space=(0.07, 0.03, 0.10),
          nebulae=[(0.8, 0.3, 0.9), (0.95, 0.4, 0.6), (0.5, 0.3, 0.95)],
          galaxies=(1.0, 0.75, 0.95), looks={"meadow": GREY, "desert": PURPLE})),
    ("Inside Out", (0.4, 0.95, 0.75), [
        "Ship in a Bottle", "Mail Slot", "Nesting Dolls", "Inside Job", "Big Gulp"],
     dict(space=(0.02, 0.07, 0.05),
          nebulae=[(0.3, 0.95, 0.6), (0.2, 0.7, 0.9), (0.7, 0.9, 0.3)],
          galaxies=(0.8, 1.0, 0.85), looks={})),
    ("Rock Belt", (0.75, 0.75, 0.85), [
        "Minefield", "Waiting Room", "Turntable"],
     dict(space=(0.08, 0.05, 0.04),
          nebulae=[(0.9, 0.5, 0.2), (0.8, 0.35, 0.15), (0.75, 0.6, 0.35)],
          galaxies=(1.0, 0.85, 0.65), looks={"meadow": ORANGE, "ocean": GREY})),
    ("Shark Bay", (0.45, 0.6, 0.95), [
        "Shark!", "Lure"],
     dict(space=(0.02, 0.04, 0.10),
          nebulae=[(0.2, 0.4, 0.95), (0.3, 0.7, 0.9), (0.5, 0.3, 0.8)],
          galaxies=(0.75, 0.85, 1.0), looks={"meadow": TEAL})),
    ("Rush Hour", (1.0, 0.55, 0.3), [
        "Last Bus", "Hop To It", "Tick Tock", "Express"],
     dict(space=(0.09, 0.04, 0.05),
          nebulae=[(0.95, 0.4, 0.25), (0.9, 0.6, 0.2), (0.8, 0.3, 0.5)],
          galaxies=(1.0, 0.8, 0.7), looks={"meadow": TEAL})),
    ("Weird Space", (0.75, 0.5, 1.0), [
        "Shortcut", "Event Horizon", "Hairpin", "Spaghetti Junction", "Peekaboo"],
     dict(space=(0.03, 0.02, 0.07),
          nebulae=[(0.6, 0.2, 0.95), (0.2, 0.9, 0.95), (0.95, 0.3, 0.7)],
          galaxies=(0.85, 0.7, 1.0), looks={"meadow": PURPLE})),
    ("Bounce House", (1.0, 0.45, 0.65), [
        "Trampoline", "Boing!", "Force Field", "Bouncer"],
     dict(space=(0.07, 0.03, 0.06),
          nebulae=[(1.0, 0.4, 0.6), (0.4, 0.7, 1.0), (1.0, 0.8, 0.3)],
          galaxies=(1.0, 0.8, 0.9), looks={})),
    ("Kickback", (1.0, 0.4, 0.3), [
        "Kickback", "Push Off", "Ping Pong", "Flinch"],
     dict(space=(0.08, 0.03, 0.03),
          nebulae=[(1.0, 0.35, 0.25), (0.95, 0.6, 0.2), (0.6, 0.25, 0.4)],
          galaxies=(1.0, 0.8, 0.7), looks={})),
    ("Solar Wind", (0.6, 0.85, 1.0), [
        "Tailwind", "Crosswind", "Headwind", "Home at Last"],
     dict(space=(0.02, 0.05, 0.09),
          nebulae=[(0.5, 0.8, 1.0), (0.9, 0.9, 1.0), (0.3, 0.5, 0.9)],
          galaxies=(0.85, 0.95, 1.0), looks={})),
]
for _level in LEVELS:
    for _b in _level["bodies"]:
        if _b.get("spots"):
            _b.setdefault("shut", True)   # a boss's mouth is shut to begin with
LEVELS = []
legacy_id = 0
WORLDS = []     # (name, colour, first, last level number)
for w, (name, rgb, titles, theme) in enumerate(WORLD_LEVELS):
    first = len(LEVELS) + 1
    for k, title in enumerate(titles):
        level = _BY_TITLE[title]
        # Shown as world-stage, as in "2-3".
        # Keep scene IDs (and therefore saved stars) attached to their puzzles.
        if "id" not in level:
            legacy_id += 1
            level["id"] = legacy_id
        level["label"] = f"{w + 1}-{k + 1}"
        level["theme"] = theme
        for b in level["bodies"]:
            look = theme["looks"].get(b["style"])
            if look and not (b.get("sun") or b.get("ice")):
                b["fill"], b["stroke"], b["style"] = look
        LEVELS.append(level)
    WORLDS.append((name, rgb, first, len(LEVELS)))
assert len(LEVELS) == len(_BY_TITLE), "every level belongs to exactly one world"
assert sorted(level["id"] for level in LEVELS) == list(range(1, len(LEVELS) + 1))
