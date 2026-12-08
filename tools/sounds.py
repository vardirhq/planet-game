#!/usr/bin/env python3
"""Writes the game's sounds and music into audio/, made from plain waves.

Run `python3 tools/sounds.py` after changing a sound here; the WAV files are
committed so the game needs nothing else. Everything is mono, 22,050 samples a
second, 16-bit, and made the same way every time (the noise is seeded).
"""

import math
import random
import struct
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RATE = 22050


def write(name, samples):
    peak = max(1e-9, max(abs(s) for s in samples))
    scale = 0.9 / peak if peak > 0.9 else 1.0
    path = ROOT / "audio" / f"{name}.wav"
    path.parent.mkdir(exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(s * scale * 32767)) for s in samples))


def envelope(i, n, attack=0.01, release=0.3):
    """Rises over `attack` seconds and falls away over the last `release` fraction."""
    t = i / RATE
    a = min(1.0, t / attack) if attack > 0 else 1.0
    tail = n * release
    r = min(1.0, (n - i) / tail) if tail > 0 else 1.0
    return a * r


def tone(freq, seconds, wave_shape="sine", attack=0.01, release=0.5, volume=1.0, bend=0.0):
    """One note; `bend` slides the pitch by that many octaves over the note."""
    n = int(seconds * RATE)
    out, phase = [], 0.0
    for i in range(n):
        f = freq * 2 ** (bend * i / n)
        phase += f / RATE
        x = phase % 1.0
        if wave_shape == "sine":
            v = math.sin(phase * math.tau)
        elif wave_shape == "triangle":
            v = 4 * abs(x - 0.5) - 1
        else:  # a soft square
            v = math.tanh(3 * math.sin(phase * math.tau))
        out.append(v * envelope(i, n, attack, release) * volume)
    return out


def noise(seconds, rng, attack=0.01, release=0.6, volume=1.0, smooth=0.0):
    """Hiss; `smooth` near 1 rumbles, near 0 hisses."""
    n = int(seconds * RATE)
    out, last = [], 0.0
    for i in range(n):
        last = last * smooth + rng.uniform(-1, 1) * (1 - smooth)
        out.append(last * envelope(i, n, attack, release) * volume)
    return out


def mix(*parts, at=None):
    at = at or [0.0] * len(parts)
    n = max(int(o * RATE) + len(p) for p, o in zip(parts, at))
    out = [0.0] * n
    for p, o in zip(parts, at):
        s = int(o * RATE)
        for i, v in enumerate(p):
            out[s + i] += v
    return out


def note(name):
    """A note's frequency: "A4" is 440."""
    steps = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}
    k = steps[name[0]] + (1 if "#" in name else 0) + 12 * (int(name[-1]) - 4)
    return 440.0 * 2 ** (k / 12)


def music(rng):
    """A slow, quiet loop: soft chords under a few high bell notes, 16 seconds."""
    chords = [["C3", "G3", "E4"], ["A2", "E3", "C4"], ["F2", "C3", "A3"], ["G2", "D3", "B3"]]
    bells = ["E5", "G5", "C6", "B5", "A5", "E5", "D5", "G5"]
    parts, at = [], []
    for k, chord in enumerate(chords):
        for name in chord:
            parts.append(tone(note(name), 4.6, "sine", attack=1.2, release=0.4, volume=0.22))
            at.append(k * 4.0)
            # A second voice a touch sharp, for a slow shimmer.
            parts.append(tone(note(name) * 1.004, 4.6, "triangle", attack=1.5, release=0.4,
                              volume=0.06))
            at.append(k * 4.0)
    for k, name in enumerate(bells):
        parts.append(tone(note(name), 1.8, "sine", attack=0.005, release=0.95, volume=0.09))
        at.append(0.5 + k * 2.0 + rng.uniform(-0.05, 0.05))
    out = mix(*parts, at=at)
    n = 16 * RATE
    # Fold the tail that runs past the loop back onto its start, so it loops cleanly.
    head = out[:n]
    for i, v in enumerate(out[n:]):
        head[i] += v
    return head


def main():
    rng = random.Random(7)
    write("jump", tone(330, 0.18, "triangle", attack=0.005, release=0.8, volume=0.5, bend=1.0))
    write("land", mix(noise(0.16, rng, release=0.9, volume=0.5, smooth=0.9),
                      tone(110, 0.14, "sine", release=0.9, volume=0.6, bend=-0.6)))
    write("launch", mix(noise(0.9, rng, attack=0.05, release=0.7, volume=0.6, smooth=0.7),
                        tone(90, 0.9, "square", attack=0.05, release=0.7, volume=0.25, bend=1.5)))
    write("star", mix(tone(note("E6"), 0.25, "sine", release=0.9, volume=0.4),
                      tone(note("B6"), 0.35, "sine", release=0.9, volume=0.3), at=[0.0, 0.07]))
    write("fail", mix(tone(220, 0.35, "square", release=0.8, volume=0.25, bend=-0.7),
                      noise(0.3, rng, release=0.8, volume=0.25, smooth=0.5)))
    write("switch", mix(tone(1200, 0.03, "square", release=0.9, volume=0.3),
                        tone(800, 0.05, "square", release=0.9, volume=0.3), at=[0.0, 0.05]))
    write("pickup", mix(*[tone(note(n), 0.16, "triangle", release=0.8, volume=0.35)
                          for n in ["C5", "E5", "G5"]], at=[0.0, 0.06, 0.12]))
    write("home", mix(*[tone(note(n), 0.7, "triangle", release=0.85, volume=0.35)
                        for n in ["C5", "E5", "G5", "C6"]], at=[0.0, 0.12, 0.24, 0.36]))
    write("boing", mix(tone(140, 0.4, "sine", attack=0.005, release=0.7, volume=0.55, bend=1.4),
                       tone(280, 0.25, "triangle", attack=0.005, release=0.8, volume=0.2, bend=1.0)))
    write("space", music(rng))


if __name__ == "__main__":
    main()
