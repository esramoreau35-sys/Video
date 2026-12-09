#!/usr/bin/env python3
"""Petite musique d'ambiance douce (nappe + arpège + basse + shaker), générée sans
échantillon ni licence. Usage : python3 tools/music.py <durée_s> <sortie.wav>"""
import sys, wave
import numpy as np

SR = 48000
BPM = 92
BEAT = 60 / BPM
rng = np.random.default_rng(3)
# Fmaj7 – Am7 – Dm7 – Bbmaj7, un accord par mesure
CHORDS = [[53, 57, 60, 64], [57, 60, 64, 67], [50, 53, 57, 60], [46, 50, 53, 57]]
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def lowpass(x, a):
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)):
        s += a * (x[i] - s); y[i] = s
    return y


def main(dur, out):
    n = int(dur * SR); t = np.arange(n) / SR
    L = np.zeros(n); R = np.zeros(n)
    bar = 4 * BEAT
    for b in range(int(dur / bar) + 1):
        ch = CHORDS[b % 4]; t0 = b * bar
        i0, i1 = int(t0 * SR), min(n, int((t0 + bar + .6) * SR))
        if i0 >= n: break
        tt = t[i0:i1] - t0
        env = np.minimum(1, tt / .5) * np.exp(-np.maximum(0, tt - bar) / .25)
        for k, m in enumerate(ch):
            f = hz(m + 12)
            v = (np.sin(2 * np.pi * f * tt) + .5 * np.sin(2 * np.pi * f * 1.004 * tt + k)) * env * .05
            L[i0:i1] += v * (1 - k * .12); R[i0:i1] += v * (.64 + k * .12)
        # basse : temps 1 et 3
        for beat in (0, 2):
            j0 = int((t0 + beat * BEAT) * SR); j1 = min(n, j0 + int(1.2 * SR))
            if j0 >= n: continue
            u = np.arange(j1 - j0) / SR
            v = np.sin(2 * np.pi * hz(ch[0] - 12) * u) * np.minimum(1, u / .01) * np.exp(-u / .5) * .16
            L[j0:j1] += v; R[j0:j1] += v
        # arpège en croches
        seq = [ch[0], ch[2], ch[1], ch[3], ch[2], ch[1], ch[3], ch[2]]
        for e, m in enumerate(seq):
            j0 = int((t0 + e * BEAT / 2) * SR); j1 = min(n, j0 + int(.7 * SR))
            if j0 >= n: continue
            u = np.arange(j1 - j0) / SR; f = hz(m + 24)
            v = np.sin(2 * np.pi * f * u + .8 * np.sin(2 * np.pi * f * 2 * u) * np.exp(-u / .05))
            v *= np.minimum(1, u / .004) * np.exp(-u / .18) * (.07 if e % 2 == 0 else .05)
            pan = .35 + .3 * (e % 3) / 2
            L[j0:j1] += v * (1 - pan) * 1.4; R[j0:j1] += v * pan * 1.4
        # shaker léger sur les doubles-croches
        for e in range(16):
            j0 = int((t0 + e * BEAT / 4) * SR); j1 = min(n, j0 + int(.06 * SR))
            if j0 >= n: continue
            u = np.arange(j1 - j0) / SR
            nz = np.diff(rng.standard_normal(j1 - j0 + 1)) * np.exp(-u / .018) * (.018 if e % 2 else .03)
            L[j0:j1] += nz * .8; R[j0:j1] += nz
    L, R = lowpass(L, .35), lowpass(R, .35)
    fade = np.minimum(1, t / 1.2) * np.minimum(1, (dur - t) / 1.8)
    st = np.stack([L * fade, R * fade], 1)
    st *= .5 / np.abs(st).max()
    with wave.open(out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())
    print(f"musique {dur:.1f} s -> {out}")


if __name__ == "__main__":
    main(float(sys.argv[1]), sys.argv[2])
