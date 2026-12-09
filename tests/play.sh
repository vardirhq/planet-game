#!/usr/bin/env bash
# Plays Tiny Worlds headless through the pinned engine's `sindri play run` and
# fails if any run misses what it expects. Each run starts its scene fresh.
#
#   tests/play.sh [path/to/sindri] [shots-dir]
#
# Run from anywhere; the engine is expected as a sibling checkout.
set -euo pipefail

here="$(cd "$(dirname "$0")/.." && pwd)"
sindri="${1:-$here/../sindri-engine/target/debug/sindri}"
shots="${2:-$here/tests/shots}"
mkdir -p "$shots"
failed=0

run() {
    local name="$1" scene="$2" steps="$3"
    local slug="${name%%:*}"
    slug="${slug// /-}"
    echo "== $name"
    # Pictures from `shot` steps are named after the run.
    steps="${steps//shot:/shot:$slug-}"
    steps="$(sed -E "s/(^| )shot( |$)/\1shot:$slug\2/g" <<<"$steps")"
    if ! "$sindri" play run "$here" --scene "$scene" --track hero --shots "$shots" \
        --size 960x540 --steps "$steps"; then
        echo "FAILED: $name"
        failed=1
    fi
}

# The level select opens, and a level button starts its level.
run "title" title.scene \
    "wait:0.5 shot expect:scene=title.scene key:Digit7 wait:0.3 expect:scene=title.scene click:level-1 wait:0.5 expect:scene=level-1.scene"
run "map pages" title.scene \
    "wait:0.3 key:ArrowRight wait:0.2 key:ArrowLeft wait:0.2 click:level-1 wait:0.5 expect:scene=level-1.scene"

# Pip walks round a planet.
run "walk" level-1.scene \
    "wait:0.5 hold:D wait:0.6 release:D wait:0.2 expect:hero.x>0.8"

# Escape pauses: Pip will not walk until RESUME. MENU pauses a rocket in
# flight, and it only comes down once Escape puts the card away.
run "pause" level-1.scene \
    "wait:0.5 key:Escape wait:0.3 hold:D wait:0.6 release:D expect:hero.x<0.3 shot click:resume-button wait:0.2 hold:D wait:0.6 release:D wait:0.2 expect:hero.x>0.8"
run "pause in flight" level-2.scene \
    "wait:0.3 place:hero=2.171,1.520 wait:0.4 key:Space hold:A wait:1.8 release:A key:Space wait:0.4 click:menu-button wait:4 expect:falls=0 key:Escape wait:3 expect:falls=1"
run "pause to levels" level-1.scene \
    "wait:0.5 key:Escape wait:0.3 click:levels-button wait:0.4 expect:scene=title.scene"

# A rocket aimed off into space comes back to its pad, ready to try again.
run "lost in space" level-2.scene \
    "wait:0.3 place:hero=2.171,1.520 wait:0.4 key:Space hold:A wait:1.8 release:A key:Space wait:3 expect:falls=1 expect:launches=1 expect:won=0 shot"

# The sun burns a rocket aimed straight at it.
run "sun" level-10.scene \
    "wait:0.3 place:hero=2.216,0.391 wait:0.4 key:Space wait:0.2 key:Space wait:1.5 expect:falls=1 expect:won=0"

# A rocket that lands on a world with no launcher comes back to its pad
# rather than leaving Pip stranded there.
run "dead end" level-3.scene \
    "wait:0.3 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 expect:aim-end-land.x=0 expect:aim-end-fail.x>2.5 key:Space wait:2.5 expect:falls=1 expect:launches=1 expect:won=0 shot"

# An asteroid smashes a rocket that flies into it, and the rocket comes back.
run "asteroid" level-43.scene \
    "wait:0.3 place:hero=1.724,1.446 wait:0.4 key:Space wait:0.2 hold:A wait:0.5 release:A key:Space wait:3 expect:falls=1 expect:launches=1 expect:won=0 shot"

# A lever slides the grey world out of the way, and only then is home in reach.
run "lever" level-16.scene \
    "wait:0.3 place:hero=2.650,0.000 wait:0.4 key:Space wait:0.2 key:Space wait:2.5 expect:falls=1 expect:won=0 key:S wait:0.2 place:hero=6.775,2.035 wait:0.4 key:Space wait:1.8 expect:hero.y<-2 shot"

# A launcher that starts too weak drops its rocket back on its own world;
# E raises the power, and the readout shows it.
run "too weak" level-13.scene \
    "wait:0.3 place:hero=1.325,2.295 wait:0.4 key:Space wait:0.2 key:Space wait:3 expect:falls=1 expect:won=0 hold:E wait:0.5 release:E shot"

# Finishing a level leads on to the next.
run "next level" level-2.scene \
    "wait:0.3 place:hero=2.171,1.520 wait:0.4 key:Space wait:0.2 hold:D wait:0.5 release:D key:Space wait:3 expect:won=1 key:N wait:0.3 expect:scene=level-3.scene"

# With the blue world's pull on, the fixed launcher's rocket is dragged
# onto it; the switch is the way through.
run "switch needed" level-25.scene \
    "wait:0.3 place:hero=2.387,0.551 wait:0.4 key:Space wait:0.2 key:Space wait:2.5 expect:falls=1 expect:won=0 shot"

# A dead launcher will not take Pip aboard until a battery is fitted.
run "dead launcher" level-32.scene \
    "wait:0.3 place:hero=2.171,1.520 wait:0.4 key:Space wait:0.2 key:Space wait:0.5 expect:launches=0"

# The battery's little world is a jump away.
run "jump for the battery" level-32.scene \
    "wait:0.3 place:hero=2.051,-1.678 wait:0.4 key:Space wait:1.5 expect:hero.x>3.2 expect:hero.y<-2.3"

# Flying home without the stranded friend sends the rocket back.
run "left behind" level-34.scene \
    "wait:0.3 place:hero=2.413,0.425 wait:0.4 key:Space wait:0.2 wait:1.067 key:Space wait:1.10 place:hero=8.770,3.614 wait:0.4 key:Space wait:0.2 hold:A wait:0.3333 release:A wait:3.883 key:Space wait:1.6 expect:falls=1 expect:won=0 shot"

# A rocket that lands on a button world rings it and comes back to its pad.
run "button" level-28.scene \
    "wait:0.3 place:hero=0.000,2.650 wait:0.4 key:Space wait:0.2 expect:aim-end-land.y>3 expect:aim-end-fail.y=0 key:Space wait:1.5 expect:falls=1 expect:launches=1 expect:won=0 wait:1.5 shot"

# Inside a hollow world there is no pull, and its wall stops a rocket that
# misses the door.
run "bonk" level-38.scene \
    "wait:0.3 place:hero=1.516,0.875 wait:0.4 key:Space wait:0.2 hold:A wait:1.0 release:A key:Space wait:2 expect:falls=1 expect:won=0 shot"

# The shark chases a flying rocket and eats it if it gets near.
run "chomp" level-46.scene \
    "wait:0.3 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:A wait:0.67 release:A key:Space wait:3 expect:falls=1 expect:won=0 shot"

# Boss: a rocket that lands on Big Gulp away from its sore spots does nothing,
# and comes back.
run "shrug" level-42.scene \
    "wait:0.3 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 hold:A wait:0.4 release:A key:Space wait:2.5 expect:falls=1 expect:launches=1 expect:won=0 shot"

# Black hole: Event Horizon's launcher fired straight ahead falls in.
run "spaghettified" level-53.scene \
    "wait:0.3 place:hero=2.450,0.000 wait:0.4 key:Space wait:0.2 key:Space wait:2.5 expect:falls=1 expect:launches=1 expect:won=0 shot"

# Rush: dawdle on Last Bus and home leaves without Pip; the level starts again
# with the clock full.
run "too slow" level-48.scene \
    "wait:15.3 expect:left<0.01 wait:0.8 shot wait:2.0 expect:left>13 expect:won=0"

# Every level, finished with every star (written by tools/level.py).
source "$here/tests/solutions.sh"

exit "$failed"
