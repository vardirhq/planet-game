# Tiny Worlds

A small 2D planet platformer made with [Sindri](https://github.com/vardirhq/sindri-engine).
Pip the astronaut runs and jumps around tiny round planets. Each planet pulls
Pip towards its centre, so you can walk all the way round one, and a jump from
its edge can drop you onto the next. Collect every star, then reach the rocket
to fly home.

- **Move:** A / D or the arrow keys. On a phone, use the on-screen < and > buttons.
- **Jump:** Space, W or Up, or the JUMP button.
- **Launch pads** (teal) throw Pip much higher. One of them is the only way to
  reach the last planet.
- **Spikes** and drifting off into empty space send Pip back to the last safe
  landing.
- **R** restarts.

## Run locally

Keep this repository and `vardirhq/sindri-engine` as sibling checkouts, and
check out the engine at the revision in `.sindri-engine`. Then, from the engine
directory:

```bash
cargo run --package sindri-player -- ../planet-game   # play it
cargo run --package sindri-editor -- ../planet-game   # open it in the editor
```

## Layout

- `main.scene`: the level. It is written by `tools/level.py`, so change the
  numbers there and run `python3 tools/level.py` instead of editing the scene by
  hand. The generator also checks that every hop between planets can be made,
  by a normal jump or from a pad. CI fails if the scene and the generator
  disagree.
- `scripts/hero.decay`: Pip, with planet gravity, running, jumping, pads,
  spikes, stars and the rocket.
- `scripts/world.decay`: the camera that follows Pip and turns with Pip, the
  spinning stars, and the rocket's lift-off.
- `scripts/hud.decay`, `scripts/game.decay`: the score, the clock, messages,
  and the state the game shares.
- `tests/play.sh`: headless gameplay runs through `sindri play run`: a hop
  between planets, spikes, getting lost in space, the launch pad, and a full
  run to lift-off.
- `tests/web/play.mjs`: the exported game in Chromium at desktop and phone
  sizes, with keyboard and touch.

## How gravity works

Sindri's 2D physics world has one gravity direction for the whole scene, so Pip
does not use it. `Hero` works out its own: the planet whose surface is nearest,
within 4.5 units, pulls Pip towards its centre. Pip's feet, and the camera,
turn to face that planet. Point and radial gravity, and a character controller
whose "up" can turn, are gaps in the engine that this game works around.

## Checks

From the engine checkout (with a `sindri` CLI built by `cargo build -p sindri-cli`):

```bash
cargo run --quiet --package decay-lsp -- --check ../planet-game
target/debug/sindri project check ../planet-game
../planet-game/tests/play.sh "$PWD/target/debug/sindri"
```

CI runs the same checks against the pinned engine (`sindri-compat.yml`). It also
exports the game for the web, checks it in a browser, and publishes it to
GitHub Pages from `main` (`pages.yml`).
