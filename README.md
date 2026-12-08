# Tiny Worlds

A small 2D rocket puzzle game made with [Sindri](https://github.com/vardirhq/sindri-engine).
Pip the astronaut is a long way from home. Each level is a little solar system:
walk round your world to a launcher, aim, and launch. The rocket's path bends
with every planet's pull, so getting home means going round planets, using a
heavy world as a slingshot, keeping clear of the sun, timing a launch at a
moving moon, threading the gaps in belts of asteroids, setting how hard a
launcher throws, riding a spinning world round, switching a planet's pull off,
keeping your footing on ice, fetching a battery for a dead launcher, and
picking up a stranded friend on the way.

Thirty-eight levels in four worlds, each level teaching one idea. Levels
are numbered by world and stage: 2-3 is the third level of World 2. Each
world has its own sky and its own kinds of planet.

**World 1, The Cradle**: the rocket and the pull of planets and suns, used
every way we could think of.

- 1-1 **Small Steps**: no rocket yet; walk, and jump from world to world.
- 1-2 **First Flight**: aim and launch.
- 1-3 **In the Way**: a planet's pull bends the flight round it.
- 1-4 **Stepping Stones**: land on a middle world and launch again from there.
- 1-5 **Wrong Way**: the launcher faces away from home; home's own pull brings
  the rocket back round.
- 1-6 **Slingshot**: home is behind a heavy world, so let it swing you round.
- 1-7 **Boomerang**: home is just below you, and the only way there is out round
  a heavy world and back.
- 1-8 **S-Bend**: weave between two heavy worlds.
- 1-9 **Long Way Round**: home hides under a big world; go over the top and
  round its back.
- 1-10 **Sun Dance**: the sun pulls hard and burns.
- 1-11 **Between Fires**: one narrow way between two suns.
- 1-12 **Moving Target**: home is a moon, so launch when it comes round.
- 1-13 **Gravity Assist**: the launcher is too weak to get home alone; time the
  launch to borrow speed from a passing moon.
- 1-14 **More Power**: a launcher that cannot turn; power up until the shot
  reaches home.
- 1-15 **Escape**: a heavy world holds on; only near full power breaks free.
- 1-16 **Easy Does It**: full power flies into the sun; only a gentle shot
  curls round it.

**World 2, Rock Belt**: belts of asteroids. They have no pull, but touch one
and the rocket is smashed, so every flight is about when as much as where.

- 2-1 **Rock Ring**: asteroids circle home; launch when a gap comes round.
- 2-2 **Breakout**: the rocks circle your own world; wait for the gap.
- 2-3 **Two Rings**: belts round both worlds, turning opposite ways; wait until
  both gaps line up.
- 2-4 **Lead the Gap**: a slow belt far away; the gap moves while you fly, so
  aim where it will be.
- 2-5 **Windmills**: slip between the blades of two turning windmills.
- 2-6 **Gauntlet**: swing round a heavy world and through a fast belt.
- 2-7 **Counter Spin**: two rings round home turning opposite ways; go just
  before both gaps line up.
- 2-8 **Minefield**: a still ring of rocks round a heavy world, with gaps only
  where one slingshot crosses it.
- 2-9 **Last Stop**: home is ringed with rocks, and power decides when you get
  there.

**World 3, Odd Worlds**: worlds that spin, switch off or are slippery.

- 3-1 **Turntable**: your world spins and carries the launcher round; launch
  when it faces home.
- 3-2 **Spin Cycle**: your world keeps turning while you aim, so the right aim
  follows home round.
- 3-3 **Carousel**: your world turns and home is a moon going round; launch when
  the two line up.
- 3-4 **Off Switch**: a heavy world drags every rocket onto it; flip the switch
  that turns its pull off.
- 3-5 **On Switch**: this time the heavy world's pull is what gets you home;
  switch it on.
- 3-6 **Both Ways**: the heavy world's pull swings you onto the middle world,
  then gets in the way; switch it off for the last leg.
- 3-7 **Thin Ice**: the middle world is ice, and Pip slides; ease onto its
  launcher.

**World 4, Lost & Found**: batteries for dead launchers and friends to find,
so each level is an errand as much as a flight.

- 4-1 **Spare Part**: the launcher is dead; jump to the little world next door
  for a battery and carry it back.
- 4-2 **Bring a Spare**: the launcher on the next world is dead, so take a
  battery with you.
- 4-3 **Stranded**: someone is stuck on the crystal world; home only counts
  once they are with you.
- 4-4 **Detour**: a friend waits on a world off the way home; go up for them
  first.
- 4-5 **Stuck Together**: a friend is stuck because their launcher is dead;
  bring them a battery and leave together.
- 4-6 **Round Trip**: two friends on two worlds, and three flights to collect
  them both.

Each world has its own sky: purple-blue for the Cradle, warm dusty brown for
the Rock Belt, deep teal with green aurorae for the Odd Worlds, and violet
twilight for Lost & Found, and its ordinary planets take the world's looks.
Each kind of planet looks its own: meadow worlds with trees, lakes and clouds,
dry rocky ones with craters and boulders, banded giants with a ring, crystal
worlds, ice worlds with polar caps, ocean worlds with islands, cratered moons,
suns with a turning corona, and home, a little village with lit windows.
Behind them drift soft nebulae, far galaxies and the odd comet. Rockets leave
a glowing trail and burst into sparks when they land or break up; stars
twinkle; Pip kicks up dust, squashes on landing, looks round on arriving
somewhere new, and trembles near a sun. Quiet music plays from the title on,
and drops away while a rocket is in flight.

Every level has three stars: one to walk to, and two in space that only the
right flight passes through. Each launcher holds one rocket. A rocket lost in
space, burnt by the sun, smashed by an asteroid, or landed on a world with no
rocket left to launch comes back to its pad so you can try again; the stars it
took go back too.

The level select is a galaxy map: a page a world, each with its own scenery,
and on it the world's levels as stops along a winding path. A stop shows its
best stars and opens once the one before is done; the next one to play wears
a gold ring. Point at a stop to see its name. Turn the page with the arrows,
or Left and Right, once there is more than one world.

## Controls

| | Keyboard | Touch |
| --- | --- | --- |
| Walk round a planet | A / D or arrows | < and > |
| Jump, board a launcher, flip a switch, launch | Space, W or Up | JUMP / LAUNCH |
| Aim (on a launcher) | A / D | < and > |
| Power (on an adjustable launcher) | Q / E | - and + |
| Step off a launcher | S or Down | OUT |
| Restart the level | R | R |
| Level select | Escape or L | MENU |
| Next level, when home | N or Enter | NEXT |

The dotted line is the start of the flight. Later levels show less of it.
The aim arrow grows with the launcher's power.

## Run locally

Keep this repository and `vardirhq/sindri-engine` as sibling checkouts, and
check out the engine at the revision in `.sindri-engine`. Then, from the engine
directory:

```bash
cargo run --package sindri-player -- ../planet-game   # play it
cargo run --package sindri-editor -- ../planet-game   # open it in the editor
```

## Making levels

Levels are data in `tools/levels.py`: planets (size, colour, how dense, whether
it is a sun, an orbit for a moon), belts of asteroids (where they circle, how
fast, and which slots are left as gaps), launchers (where, how hard they throw,
whether that can be set and between what, whether they turn, and how much
preview they show), stars, and a solution. Run
`python3 tools/level.py` to write `title.scene` and `level-N.scene`; don't edit
the scenes by hand. A planet may spin, be
icy, or have a pull that a switch on another world turns on and off; a level
with no launchers is crossed on foot. A launcher may be dead until Pip brings
it a battery, and stranded friends must all be found before home counts. A planet's look names how
`tools/looks.py` draws it. A new level also goes in `sindri.toml`'s scenes,
`LEVEL_COUNT` in `scripts/hud.decay`, and the export check in CI.

The generator flies each solution through `tools/flight.py`, a Python copy of
the game's flight. It refuses a level whose solution doesn't land where it
should, whose aim or power is too close to the edge of what works, or that
fails when launched a few frames early or late, or whose tests could not board
and set up in time to launch when the solution says. It places the space stars on the solution's own path, and writes `tests/solutions.sh` so
the tests can replay each solution in the real game. CI fails if the scenes and
the generator disagree.

The flight is the same in both places: a fixed 60 steps a second, whatever the
frame rate. Each planet pulls with `12 * mass / distance²`, where a planet's
mass is `radius² * density`, and a planet whose pull is switched off pulls
nothing but is still solid. A launcher on a spinning planet turns with it. Asteroids have no pull; touching one ends the
flight. If you change a constant, change it in
`scripts/game.decay` and `tools/flight.py` together.

## Layout

- `title.scene`, `level-1.scene` … `level-38.scene`: written by `tools/level.py`,
  with `tools/scene.py` (writing scene files) and `tools/looks.py` (how each
  kind of planet is drawn).
- `audio/`: the sounds and music, made by `tools/sounds.py` from plain waves.
- `textures/`: the particle textures, made by `tools/textures.py`.
- `scripts/hero.decay`: Pip walking (each planet pulls Pip to its centre),
  boarding, aiming, the preview, and the rocket's flight.
- `scripts/game.decay`: shared state, the flight constants, `Body` (planets,
  suns and orbiting moons) and `Rock` (asteroids in belts).
- `scripts/world.decay`: launchers, switches, the camera (it follows Pip while walking and
  shows the whole level while aiming or flying), and spinning stars.
- `scripts/hud.decay`: the level's interface, saved progress, and the title's
  galaxy map.
- `tests/play.sh`: headless runs through `sindri play run`: the title, walking,
  a lost rocket, the sun, an asteroid, going on to the next level, and every level finished
  with every star.
- `tests/web/play.mjs`: the exported game in Chromium at desktop and phone
  sizes, from the title into a level, with keyboard and touch.

## Engine gaps this works around

Sindri's 2D physics has one gravity direction for the whole scene. So walking
on round planets and the rockets' many-planet gravity are both worked out in
Decay, not by the physics engine. Point or radial gravity, and a character
controller whose "up" can turn, would let a game like this use the engine's own
physics.

## Checks

From the engine checkout (with a `sindri` CLI built by `cargo build -p sindri-cli`):

```bash
python3 ../planet-game/tools/level.py
cargo run --quiet --package decay-lsp -- --check ../planet-game
target/debug/sindri project check ../planet-game
../planet-game/tests/play.sh "$PWD/target/debug/sindri"
```

CI (`.github/workflows/ci.yml`, laid out like Borough's) runs the same checks
against the pinned engine. The engine's tools and browser player are built once
per pin and cached. CI also exports the game for the web, plays it in Chromium
at desktop and phone sizes, and publishes it to GitHub Pages from `main`.
