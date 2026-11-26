#!/usr/bin/env python3
"""Génère la voix off (Kokoro, voix française ff_siwis) phrase par phrase, puis
recalcule le minutage de toutes les animations sur la durée réelle de la voix.

Sorties :
  src/cues.js                (minutage lu par l'animation)
  output/voix_off.wav        (piste voix seule, calée sur la vidéo)
  docs/calage-voix-off.md    (texte + minutage réel)
"""
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).parent))
from cues import SECTIONS, FINAL_HOLD, TOKEN, mmss  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / ".models"
CACHE = ROOT / ".cache_voix"
VOICE, SPEED, SR = "ff_siwis", 0.80, 24000
PITCH_SEMITONES = -2.5   # voix plus grave, proche de la première vidéo (~175 Hz)
GAP_SENT = 0.85     # silence entre deux phrases
GAP_PARA = 1.6      # silence entre deux paragraphes
END_SENT = re.compile(r"[.?!…]”?$")


def tts_text(s):
    s = s.replace("’", "'").replace("“", "").replace("”", "").replace("«", "").replace("»", "")
    s = s.replace("[", "").replace("]", "").replace("…", "...")
    return re.sub(r"\s+", " ", s).strip()


def split(sec):
    """-> liste de phrases {text, cues:[(nom, fraction)], para_break_before}"""
    sents, cur, pending, para = [], {"words": [], "cues": []}, [], False
    for m in TOKEN.finditer(sec["text"]):
        name, brk, word = m.groups()
        if name:
            pending.append(name)
        elif brk:
            if cur["words"]:
                sents.append(cur); cur = {"words": [], "cues": []}
            para = True
        else:
            if not cur["words"]:
                cur["para"] = para; para = False
            pos = len(" ".join(cur["words"])) + (1 if cur["words"] else 0)
            for n in pending:
                cur["cues"].append((n, pos))
            pending = []
            cur["words"].append(word)
            if END_SENT.search(word):
                sents.append(cur); cur = {"words": [], "cues": []}
    if cur["words"]:
        sents.append(cur)
    for s in sents:
        s["text"] = " ".join(s["words"])
        s["cues"] = [(n, p / max(1, len(s["text"]))) for n, p in s["cues"]]
    return sents


def trim(a, thr=0.008):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx):
        return a
    return a[max(0, idx[0] - int(.03 * SR)): idx[-1] + int(.06 * SR)]


def synth(kokoro, text):
    CACHE.mkdir(exist_ok=True)
    key = re.sub(r"[^a-z0-9]+", "_", text.lower())[:60] + "_" + hashlib.md5(f"{text}|{VOICE}|{SPEED}".encode()).hexdigest()[:8]
    f = CACHE / f"{key}.wav"
    if f.exists():
        a, _ = sf.read(f, dtype="float32")
        return a
    a, sr = kokoro.create(tts_text(text), voice=VOICE, speed=SPEED, lang="fr-fr")
    assert sr == SR
    a = trim(a.astype(np.float32))
    sf.write(f, a, SR)
    return a


def main():
    from kokoro_onnx import Kokoro
    kokoro = Kokoro(str(MODELS / "kokoro-v1.0.onnx"), str(MODELS / "voices-v1.0.bin"))
    cues, placed, sheet = {}, [], []
    t = 0.0
    for sec in SECTIONS:
        sid = sec["id"]
        cues[f"{sid}.start"] = round(t, 2)
        t += sec["lead"]
        cues[f"{sid}.speech"] = round(t, 2)
        paras = []
        for i, s in enumerate(split(sec)):
            if i and s.get("para"):
                t += GAP_PARA - GAP_SENT
            if i == 0 or s.get("para"):
                paras.append({"t": t, "text": []})
            a = synth(kokoro, s["text"])
            d = len(a) / SR
            for n, frac in s["cues"]:
                # léger biais : l'élément apparaît un peu avant le mot (lecture confortable)
                cues[f"{sid}.{n}"] = round(t + d * frac - 0.15, 2)
            placed.append((t, a))
            paras[-1]["text"].append(s["text"])
            print(f"  {mmss(t)} ({d:4.1f}s) {s['text'][:70]}")
            t += d + GAP_SENT
        t -= GAP_SENT
        cues[f"{sid}.speechEnd"] = round(t, 2)
        sheet.append((sec, cues[f"{sid}.start"], paras))
        t += sec["tail"]
        cues[f"{sid}.end"] = round(t, 2)
    cues["final.start"] = round(t - SECTIONS[-1]["tail"] + 0.6, 2)
    cues["video.end"] = round(cues["final.start"] + FINAL_HOLD, 2)

    (ROOT / "src" / "cues.js").write_text(
        "// Généré par tools/voice.py (minutage réel de la voix off) — ne pas modifier à la main\n"
        f"window.CUES = {json.dumps(cues, indent=1)};\n", encoding="utf-8")

    track = np.zeros(int((cues["video.end"] + 1) * SR), dtype=np.float32)
    for t0, a in placed:
        i = int(t0 * SR); track[i:i + len(a)] += a
    peak = np.abs(track).max()
    track *= 0.71 / peak                      # crête à -3 dBFS
    (ROOT / "output").mkdir(exist_ok=True)
    raw = ROOT / ".cache_voix" / "voix_brute.wav"
    sf.write(raw, track[: int(cues["video.end"] * SR)], SR, subtype="PCM_16")
    # Abaisse la hauteur sans changer la durée ni le timbre (formants préservés)
    import subprocess
    ratio = 2 ** (PITCH_SEMITONES / 12)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af",
                    f"rubberband=pitch={ratio:.5f}:formant=preserved:pitchq=quality:window=long",
                    "-ar", str(SR), "-ac", "1", str(ROOT / "output" / "voix_off.wav")], check=True)

    out = ["# Voix off — « Construis ta première offre digitale »", "",
           f"Voix générée (Kokoro, voix française « {VOICE} »). Durée totale : **{mmss(cues['video.end'])}**.", ""]
    for sec, start, paras in sheet:
        out += [f"## {sec['num']}. {sec['title']} — {mmss(start)} à {mmss(cues[sec['id'] + '.end'])}", ""]
        for p in paras:
            out += [f"**[{mmss(p['t'])}]** " + " ".join(p["text"]), ""]
    out += [f"## Écran final — {mmss(cues['final.start'])} à {mmss(cues['video.end'])}", ""]
    (ROOT / "docs" / "calage-voix-off.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    for sec in SECTIONS:
        print(sec["id"], mmss(cues[sec["id"] + ".start"]), "→", mmss(cues[sec["id"] + ".end"]))
    print("fin", mmss(cues["video.end"]))


if __name__ == "__main__":
    main()
