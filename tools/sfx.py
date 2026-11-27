#!/usr/bin/env python3
"""Synthétise les petits effets sonores (pop, clic, tick, whoosh, ding, crayon) aux instants
exportés par la page (output/sfx_events.json) -> output/sfx.wav (48 kHz mono)."""
import json, sys, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(7)

def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-t / decay)

def pop():
    n = int(.12 * SR); t = np.arange(n) / SR
    f = 260 + 900 * np.exp(-t / .018)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .035)
    return s * .55

def tick():
    n = int(.08 * SR); t = np.arange(n) / SR
    f = 700 + 1300 * np.exp(-t / .01)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .02) * .32

def click():
    n = int(.05 * SR)
    noise = rng.standard_normal(n)
    noise = np.convolve(noise, [1, -1], 'same')        # passe-haut simple
    t = np.arange(n) / SR
    body = np.sin(2 * np.pi * 2300 * t)
    return (noise * .25 + body * .6) * env(n, .0005, .006) * .5

def whoosh():
    n = int(.7 * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    out = np.zeros(n); y = 0.0
    cut = 0.02 + 0.25 * np.sin(np.pi * t / t[-1])     # filtre qui s'ouvre puis se ferme
    for i in range(n):
        y += cut[i] * (noise[i] - y); out[i] = y
    e = np.sin(np.pi * t / t[-1]) ** 2
    return out * e * .5

def ding():
    n = int(1.6 * SR); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * t) for f, a in [(1318.5, 1), (1975.5, .45), (2637, .2)])
    return s * env(n, .003, .45) * .16

def pencil():
    """Trait de crayon : frottement granuleux, filtré, en petits à-coups."""
    n = int(.9 * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    hp = np.convolve(noise, [1, -1], 'same')
    bp = np.convolve(hp, np.ones(6) / 6, 'same')            # garde les médiums-aigus
    grain = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 7 * t)) # petits à-coups du geste
    e = np.minimum(1, t / .05) * np.minimum(1, (t[-1] - t) / .12)
    return bp * grain * e * .35

GEN = {"pop": pop, "tick": tick, "click": click, "whoosh": whoosh, "ding": ding, "pencil": pencil}

def main(events_path, out_path, gain_db=-12.0):
    data = json.load(open(events_path))
    dur = data["end"] + 1
    mix = np.zeros(int(dur * SR) + SR)
    cache = {k: f() for k, f in GEN.items()}
    for ev in data["events"]:
        s = cache[ev["type"]]; i = int(ev["t"] * SR)
        mix[i:i + len(s)] += s[: len(mix) - i]
    mix *= 10 ** (gain_db / 20)
    peak = np.abs(mix).max()
    if peak > .89: mix *= .89 / peak
    pcm = (np.clip(mix[: int(dur * SR)], -1, 1) * 32767).astype(np.int16)
    st = pcm
    with wave.open(out_path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
    print(f"{len(data['events'])} effets, crête {20*np.log10(max(np.abs(mix).max(),1e-9)):.1f} dBFS -> {out_path}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else -12.0)
