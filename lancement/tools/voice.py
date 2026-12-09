#!/usr/bin/env python3
"""Voix off générée avec Kokoro (voix française ff_siwis), sans phonétiseur externe :
le texte est donné directement en phonétique (API), morceau de sous-titre par morceau.

Sorties :
  output/voix_off.wav   piste voix seule (48 kHz mono)
  src/voice.js          début/fin réels de chaque sous-titre -> l'animation se recale dessus
Modèle attendu dans .models/ (kokoro-v1.0.onnx, voices-v1.0.bin) ou via KOKORO_DIR.
"""
import json, os, subprocess, sys, wave
from pathlib import Path
import numpy as np
import onnxruntime as ort

ROOT = Path(__file__).resolve().parent.parent
MODELS = Path(os.environ.get("KOKORO_DIR", ROOT / ".models"))
VOICE, SPEED, SR = "ff_siwis", 0.92, 24000
PITCH_SEMITONES = -1.5      # un peu plus grave, plus posé
LEAD = 0.30                 # silence avant la première phrase
GAP_SENT = 0.32             # entre deux phrases d'une même scène
GAP_SCENE = 0.55            # entre deux scènes
TAIL = 2.3                  # écran final après la dernière phrase

# Une ligne = un sous-titre (même ordre que SUBS dans src/index.html).
# (phonétique, nouvelle phrase ?, nouvelle scène ?)
CHUNKS = [
    ("mɔ̃ kˈoʧiŋ ɛ̃dividɥˈɛl", 1, 1),
    ("ɛt a sɛ̃k sˈɑ̃ katʁəvɛ̃diznˈœf øʁˈo,", 0, 0),
    ("o ljˈø də ɥi sˈɑ̃ katʁəvɛ̃diznˈœf,", 0, 0),
    ("puʁ le si pʁəmjˈɛʁ.", 0, 0),
    ("mwˈa, sɛ ɛzʁˈa.", 1, 1),
    ("si ty vˈø tə lɑ̃sˈe ɑ̃ lˈiɲ", 1, 0),
    ("mɛ kə ty nə sɛ pˈa paʁ ˈu kɔmɑ̃sˈe,", 0, 0),
    ("ʒə takɔ̃pˈaɲ pɑ̃dˈɑ̃ katʁə səmˈɛn.", 0, 0),
    ("ɑ̃sˈɑ̃bl,", 1, 1),
    ("ɔ̃ klaʁifˈi tɔ̃n idˈe,", 0, 0),
    ("ɔ̃ kɔ̃stʁɥˈi tɔ̃n ˈɔfʁ,", 0, 0),
    ("e ɔ̃ pʁepˈaʁ te pʁəmjˈe kɔ̃tənˈy.", 0, 0),
    ("ʃak səmˈɛn,", 1, 1),
    ("ɔ̃ sə ʁətʁˈuv kaʁɑ̃tsɛ̃k minˈyt ɑ̃ vizjˈo,", 0, 0),
    ("e ty a œ̃ ɡˈid", 0, 0),
    ("puʁ avɑ̃sˈe ɑ̃tʁə no ʁɑ̃devˈu.", 0, 0),
    ("ty vˈø kɔ̃ paʁl də tɔ̃n idˈe?", 1, 1),
    ("ekʁimwˈa, elˈɑ̃,", 1, 0),
    ("ɑ̃ mesˈaʒ pʁivˈe.", 0, 0),
]

VOCAB = {';': 1, ':': 2, ',': 3, '.': 4, '!': 5, '?': 6, '—': 9, '…': 10, '"': 11, '(': 12, ')': 13,
         ' ': 16, '̃': 17, 'ʣ': 18, 'ʥ': 19, 'ʦ': 20, 'ʨ': 21, 'ᵝ': 22, 'A': 24, 'I': 25, 'O': 31,
         'Q': 33, 'S': 35, 'T': 36, 'W': 39, 'Y': 41, 'ᵊ': 42, 'a': 43, 'b': 44, 'c': 45, 'd': 46, 'e': 47,
         'f': 48, 'h': 50, 'i': 51, 'j': 52, 'k': 53, 'l': 54, 'm': 55, 'n': 56, 'o': 57, 'p': 58, 'q': 59,
         'r': 60, 's': 61, 't': 62, 'u': 63, 'v': 64, 'w': 65, 'x': 66, 'y': 67, 'z': 68, 'ɑ': 69, 'ɐ': 70,
         'ɒ': 71, 'æ': 72, 'β': 75, 'ɔ': 76, 'ɕ': 77, 'ç': 78, 'ɖ': 80, 'ð': 81, 'ʤ': 82, 'ə': 83, 'ɚ': 85,
         'ɛ': 86, 'ɜ': 87, 'ɟ': 90, 'ɡ': 92, 'ɥ': 99, 'ɨ': 101, 'ɪ': 102, 'ʝ': 103, 'ɯ': 110, 'ɰ': 111,
         'ŋ': 112, 'ɳ': 113, 'ɲ': 114, 'ɴ': 115, 'ø': 116, 'ɸ': 118, 'θ': 119, 'œ': 120, 'ɹ': 123, 'ɾ': 125,
         'ɻ': 126, 'ʁ': 128, 'ɽ': 129, 'ʂ': 130, 'ʃ': 131, 'ʈ': 132, 'ʧ': 133, 'ʊ': 135, 'ʋ': 136, 'ʌ': 138,
         'ɣ': 139, 'ɤ': 140, 'χ': 142, 'ʎ': 143, 'ʒ': 147, 'ʔ': 148, 'ˈ': 156, 'ˌ': 157, 'ː': 158, 'ʰ': 162,
         'ʲ': 164, 'ᵻ': 177}


class TTS:
    def __init__(self):
        self.sess = ort.InferenceSession(str(MODELS / "kokoro-v1.0.onnx"), providers=["CPUExecutionProvider"])
        self.voice = np.load(MODELS / "voices-v1.0.bin")[VOICE]

    def __call__(self, ipa):
        bad = [c for c in ipa if c not in VOCAB]
        if bad: raise ValueError(f"symboles inconnus {bad} dans {ipa}")
        ids = [VOCAB[c] for c in ipa]
        tokens = np.array([[0, *ids, 0]], dtype=np.int64)
        style = self.voice[len(ids)].astype(np.float32)
        a = self.sess.run(None, {"tokens": tokens, "style": style, "speed": np.array([SPEED], np.float32)})[0]
        return trim(np.asarray(a, np.float32).reshape(-1))


def trim(a, thr=0.01):
    idx = np.where(np.abs(a) > thr)[0]
    if not len(idx): return a
    return a[max(0, idx[0] - int(.02 * SR)): idx[-1] + int(.05 * SR)]


def main():
    tts = TTS()
    # regroupe les morceaux en phrases
    sents = []
    for i, (ipa, new_sent, new_scene) in enumerate(CHUNKS):
        if new_sent or not sents: sents.append({"chunks": [], "scene": new_scene})
        sents[-1]["chunks"].append(i)
    t, placed, times = LEAD, [], [None] * len(CHUNKS)
    for k, s in enumerate(sents):
        if k: t += GAP_SCENE if s["scene"] else GAP_SENT
        ids = s["chunks"]
        audio = tts(" ".join(CHUNKS[i][0] for i in ids))
        d = len(audio) / SR
        # bornes des morceaux : durée du début de phrase jusqu'à ce morceau
        bounds = [0.0]
        for j in range(1, len(ids)):
            bounds.append(len(tts(" ".join(CHUNKS[i][0] for i in ids[:j]))) / SR)
        bounds = [min(b, d) for b in bounds] + [d]
        for j, i in enumerate(ids):
            times[i] = [round(t + bounds[j], 2), round(t + bounds[j + 1], 2)]
        placed.append((t, audio))
        print(f"  {t:5.2f}s  ({d:4.2f}s)  phrase {k + 1}")
        t += d
    end = round(t + TAIL, 2)

    track = np.zeros(int((end + .5) * SR), np.float32)
    for t0, a in placed:
        i = int(t0 * SR); track[i:i + len(a)] += a
    track = track[: int(end * SR)]
    track *= 0.7 / np.abs(track).max()
    raw = ROOT / "output" / "voix_brute.wav"
    raw.parent.mkdir(exist_ok=True)
    with wave.open(str(raw), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((track * 32767).astype(np.int16).tobytes())
    ratio = 2 ** (PITCH_SEMITONES / 12)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af",
                    f"rubberband=pitch={ratio:.5f}:formant=preserved:pitchq=quality:window=long",
                    "-ar", "48000", "-ac", "1", str(ROOT / "output" / "voix_off.wav")], check=True)
    raw.unlink()
    (ROOT / "src" / "voice.js").write_text(
        "// Généré par tools/voice.py : début et fin réels de chaque sous-titre dans la voix off.\n"
        f"window.VOICE = {json.dumps({'subs': times, 'end': end})};\n", encoding="utf-8")
    print(f"voix off : {end:.2f} s -> output/voix_off.wav, src/voice.js")


if __name__ == "__main__":
    main()
