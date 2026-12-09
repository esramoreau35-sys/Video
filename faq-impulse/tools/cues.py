#!/usr/bin/env python3
"""Minutage de la vidéo « FAQ : mon accompagnement Impulse » (format vertical 9:16).

Le texte ci-dessous est celui que tu dis face caméra. Les repères {nom} sont
placés juste avant le mot qui déclenche un élément à l'écran. Le temps de chaque
mot est estimé avec un débit naturel de face caméra (environ 2,7 mots/seconde,
plus de courtes pauses sur la ponctuation).

Chaque question commence par la barre de recherche (sans voix) : la question
s'écrit, la flèche est cliquée, un flash blanc, puis tu réponds.

Sorties : src/cues.js (minutage + sous-titres) et docs/minutage.json
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

WORD = 1 / 2.7     # secondes par mot
COMMA = 0.25       # pause sur , ; :
STOP = 0.5         # pause sur . ? !
TYPE_CHAR = 0.06   # vitesse de frappe dans la barre de recherche
BAR_IN = 0.45      # la barre entre, puis la frappe commence
AFTER_TYPE = 0.9   # temps pour lire la question avant le clic
CLICK_TO_FLASH = 0.35
FLASH_TO_SPEECH = 0.3

SECTIONS = [
    {"id": "intro", "title": "Ouverture", "lead": 0.9, "tail": 0.7,
     "text": "Les *questions* que vous me posez le plus sur {acc}mon *accompagnement*."},
    {"id": "q1", "title": "C’est pour qui ?", "question": "C’est pour qui ?", "tail": 2.0,
     "text": "{toi}Pour *toi* si tu veux {creer}*créer* quelque chose en ligne mais que tu sais pas {ou}par où *commencer*."},
    {"id": "q2", "title": "Ça dure combien de temps ?", "question": "Ça dure combien de temps ?", "tail": 3.2,
     "text": "{mois}Un *mois* complet, avec {visio}une visio chaque *semaine*."},
    {"id": "q3", "title": "Ça coûte combien ?", "question": "Ça coûte combien ?", "tail": 2.2, "pre": 1.4,
     "text": "{quatre}Pour les *quatre* premières, c’est {prix}*599* € {temo}en échange d’un *témoignage*."},
    {"id": "q4", "title": "Faut être douée ?", "question": "Faut être douée ?", "tail": 2.0,
     "text": "{pas}Pas du *tout*. {besoin}Pas besoin d’avoir {aud}une *audience*, ni d’être {sure}sûre de ton *idée*."},
    {"id": "fin", "title": "Appel découverte", "lead": 0.6, "tail": 3.0,
     "text": "Si tu veux savoir si c’est fait pour *toi*, {appel}l’appel découverte est {gratuit}*gratuit*. {bio}Lien en *bio*."},
]

TOKEN = re.compile(r"\{(\w+)\}|(\S+)")


def spoken_words(w):
    """Nombre de mots réellement prononcés (599 € = « cinq cent quatre-vingt-dix-neuf euros »)."""
    if re.search(r"\d", w):
        return 4
    return 1


def timeline():
    cues, subs, sheet = {}, [], []
    t = 0.0
    for sec in SECTIONS:
        sid = sec["id"]
        cues[f"{sid}.start"] = round(t, 2)
        if "question" in sec:
            q = sec["question"]
            type_dur = len(q) * TYPE_CHAR
            cues[f"{sid}.type"] = round(t + BAR_IN, 2)
            cues[f"{sid}.typeDur"] = round(type_dur, 2)
            click = t + BAR_IN + type_dur + AFTER_TYPE
            cues[f"{sid}.click"] = round(click, 2)
            cues[f"{sid}.flash"] = round(click + CLICK_TO_FLASH, 2)
            t = click + CLICK_TO_FLASH + FLASH_TO_SPEECH + sec.get("pre", 0)
        else:
            t += sec["lead"]
        cues[f"{sid}.speech"] = round(t, 2)
        words = []           # (mot, début, fin)
        for m in TOKEN.finditer(sec["text"]):
            name, raw = m.groups()
            w = (raw or "").replace("*", "")
            if name:
                cues[f"{sid}.{name}"] = round(t - 0.1, 2)   # l'élément arrive juste avant le mot
                continue
            d = WORD * spoken_words(w)
            words.append((raw, t, t + d))
            t += d
            if w[-1] in ",;:":
                t += COMMA
            elif w[-1] in ".?!":
                t += STOP
        cues[f"{sid}.speechEnd"] = round(words[-1][2], 2)
        # sous-titres : 3 ou 4 mots à la fois, coupés sur la ponctuation
        chunk = []
        for i, (w, a, b) in enumerate(words):
            chunk.append((w, a, b))
            nxt = words[i + 1][0] if i + 1 < len(words) else None
            w = w.replace("*", "")
            if len(chunk) >= 4 or w[-1] in ",.?!" or nxt is None or (len(chunk) >= 3 and len(nxt) > 9):
                subs.append({"t": round(chunk[0][1], 2), "e": round(chunk[-1][2] + 0.15, 2),
                             "text": " ".join(x[0] for x in chunk)})
                chunk = []
        t = words[-1][2] + sec["tail"]
        cues[f"{sid}.end"] = round(t, 2)
        sheet.append({"id": sid, "title": sec["title"], "question": sec.get("question"),
                      "start": cues[f"{sid}.start"], "speech": cues[f"{sid}.speech"],
                      "end": cues[f"{sid}.end"], "text": re.sub(r"\{\w+\}", "", sec["text"]).replace("*", "")})
    cues["video.end"] = round(t, 2)
    # deux sous-titres ne se chevauchent jamais
    for a, b in zip(subs, subs[1:]):
        a["e"] = min(a["e"], b["t"])
    return cues, subs, sheet


def mmss(s):
    return f"{int(s // 60)}:{s % 60:04.1f}"


def main():
    cues, subs, sheet = timeline()
    (ROOT / "src" / "cues.js").write_text(
        "// Généré par tools/cues.py — ne pas modifier à la main\n"
        f"window.CUES = {json.dumps(cues, indent=1)};\n"
        f"window.SUBS = {json.dumps(subs, ensure_ascii=False, indent=1)};\n", encoding="utf-8")
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "minutage.json").write_text(
        json.dumps({"end": cues["video.end"], "sections": sheet, "subs": subs}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    for s in sheet:
        print(f"{s['id']:6} {mmss(s['start'])} voix {mmss(s['speech'])} → fin {mmss(s['end'])}")
    print("durée", mmss(cues["video.end"]))


if __name__ == "__main__":
    main()
