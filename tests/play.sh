#!/usr/bin/env bash
# Plays Tiny Worlds headless through the pinned engine's `sindri play run` and
# fails if any run misses what it expects. Each run starts the scene fresh.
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
    local name="$1" steps="$2"
    echo "== $name"
    if ! "$sindri" play run "$here" --track hero --shots "$shots" --size 960x540 --steps "$steps"; then
        echo "FAILED: $name"
        failed=1
    fi
}

# An ordinary jump from Meadow's edge falls into Ember's pull and lands there.
run "hop to the next planet" \
    "wait:0.3 hold:D wait:0.8 key:Space wait:1.0 release:D wait:1.0 expect:hero.x>5.5 expect:hero.x<9.5 shot:hop"

# Spikes send Pip back to the last safe landing.
run "spikes" \
    "wait:0.3 place:hero=14.93,0.97 wait:0.3 expect:falls=1 expect:hero.x<1"

# Drifting out of every planet's pull brings Pip back too.
run "lost in space" \
    "wait:0.3 place:hero=4,-20 wait:1.0 expect:falls=0 wait:1.5 expect:falls=1"

# Grape's launch pad is the only way to Harbour, too far for a jump.
run "launch pad" \
    "wait:0.2 place:hero=15.68,0.33 wait:0.3 hold:D wait:0.3 release:D wait:2.5 expect:hero.x>18 shot:pad"

# The rocket will not leave until every star is in.
run "rocket waits for the stars" \
    "wait:0.2 place:hero=22.63,6.59 wait:1.0 expect:won=0"

# Every star, then the rocket: lift-off and the win banner.
run "every star and home" \
    "wait:0.2 place:hero=-3.12,1.8 wait:0.2 place:hero=7.5,5.7 wait:0.2 place:hero=6.68,-0.26 wait:0.2 place:hero=15.0,-4.1 wait:0.2 place:hero=11.03,-9.32 wait:0.2 place:hero=16.3,-8.6 wait:0.2 place:hero=17.49,1.36 wait:0.2 expect:stars=7 place:hero=22.63,6.59 wait:0.2 expect:won=1 wait:2.5 shot:won"

exit "$failed"
