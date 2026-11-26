#!/usr/bin/env python3
"""Calcule le minutage de la vidéo à partir du texte de la voix off.

Chaque section contient le texte exact de la voix off, avec des repères {nom}
placés juste avant le mot qui déclenche un élément à l'écran.
Le temps de chaque repère est estimé avec un débit de parole naturel
(environ 145 mots/minute + pauses sur la ponctuation).

Sortie : src/cues.js (lu par la page d'animation) et docs/calage-voix-off.md
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

WORD = 1 / 2.62      # secondes par mot
COMMA = 0.22         # pause sur , ; :
STOP = 0.45          # pause sur . ? ! …
PARA = 0.9           # pause entre deux paragraphes

SECTIONS = [
    {
        "id": "s1", "num": 1, "title": "Repars de ta niche",
        "lead": 3.6,   # écran titre muet avant la première phrase
        "tail": 5.0,
        "text": """{intro}Dans la première vidéo, tu as choisi {niche}une niche, {pers}une personne que tu veux aider et {prob}un problème précis. {reprends}Reprends tes trois premières réponses. Aujourd’hui, on va s’en servir pour construire {offre}une offre que cette personne pourra comprendre et acheter en ligne.

{exemple}On garde notre exemple. Ta cliente vient d’acheter {machine}une machine à coudre. Elle veut réaliser {pochette}une pochette, mais elle bloque dès qu’elle doit {bloque}enfiler sa machine. {maintenant}Maintenant, qu’est-ce que tu peux lui proposer {question}pour l’aider à avancer ?""",
    },
    {
        "id": "s2", "num": 2, "title": "Définis le résultat",
        "lead": 3.4, "tail": 6.0,
        "text": """{q}Commence par te demander ce que ta cliente aura obtenu ou ce qu’elle saura faire à la fin. {ex}Dans notre exemple, {repart}elle repart avec une pochette qu’elle a cousue elle-même. {sait}Elle sait aussi {enfiler}enfiler sa machine et {droite}faire une couture droite. {detail}Quand tu décris ton offre, ce genre de détail aide ta cliente {projeter}à se projeter.

{atoi}À toi. Complète cette phrase : {phrase}“À la fin, ma cliente repart avec… {phrase2}et elle sait…” {idees}Si tu as plusieurs idées, choisis le résultat qui répond le plus directement au problème que tu as identifié.""",
    },
    {
        "id": "s3", "num": 3, "title": "Explique ta méthode et ce qui la distingue",
        "lead": 3.4, "tail": 4.5,
        "text": """{how}Ensuite, explique comment tu vas l’aider. {visio}Par exemple, pendant un atelier en visio, {montre}tu lui montres comment enfiler sa machine. {essaie}Elle essaie sur la sienne, {guide}tu regardes où elle bloque et tu l’aides à refaire le geste. {fiche}Après l’atelier, elle garde une fiche illustrée pour pouvoir recommencer seule.

{distingue}Dans cet exemple, ce qui distingue ton approche, c’est qu’{propre}elle s’entraîne sur sa propre machine et {support}repart avec un support qu’elle peut réutiliser. {style}Ton style, c’est {s1}de montrer le geste, {s2}de la laisser essayer et {s3}de lui faire un retour.

{telecharger}Si ton offre est un produit à télécharger, ta méthode peut se voir dans le produit lui-même. {pdf}Par exemple, un patron PDF avec une photo à chaque étape {checklist}ou une checklist pour vérifier son matériel avant de commencer.""",
    },
    {
        "id": "s4", "num": 4, "title": "Choisis le format et ce qui est inclus",
        "lead": 3.4, "tail": 4.5,
        "text": """{formats}Tu peux vendre {acc}un accompagnement en ligne, {prod}un produit digital, {deux}ou combiner les deux. {choisis}Choisis le format selon ce dont ta cliente a besoin pour atteindre le résultat.

{direct}Si elle a besoin que quelqu’un regarde son geste en direct, {ateliers}tu peux proposer des ateliers en visio. {seule}Si elle peut avancer seule avec des consignes claires, {patron}tu peux créer un patron téléchargeable avec un tutoriel. {ensemble}Tu peux aussi proposer les deux ensemble : par exemple, {i1}trois ateliers de 45 minutes en visio, {i2}un patron PDF {i3}et une fiche illustrée.

{concret}Écris concrètement ce que la cliente reçoit. {pacc}Pour un accompagnement, précise {duree}la durée, {rdv}le nombre de rendez-vous {supports}et les supports. {pprod}Pour un produit digital, précise {dl}ce qu’elle télécharge ou consulte {faire}et ce qu’elle pourra en faire.""",
    },
    {
        "id": "s5", "num": 5, "title": "Pose un premier prix",
        "lead": 3.4, "tail": 4.5,
        "text": """{tarif}Pour poser un premier tarif, regarde ce que ton offre comprend et le temps qu’elle te demande. {trois}Trois ateliers de 45 minutes, {seance}ça fait deux heures et quart de séance. Si tu ajoutes {prep}30 minutes de préparation et {suivi}15 minutes de suivi, tu arrives à {total}trois heures de travail au total pour cette cliente.

{produit}Pour un produit téléchargeable, pense {creer}au temps investi pour le créer et {maj}aux éventuelles mises à jour {rep}ou réponses aux questions. {compare}Tu peux regarder quelques offres comparables pour voir ce qui est inclus et à quel prix. {note}Puis note un premier tarif. {hesite}Si tu hésites, garde-le comme hypothèse {envisio}et on en parlera en visio.""",
    },
    {
        "id": "s6", "num": 6, "title": "Résume ton offre en une phrase",
        "lead": 3.4, "tail": 1.0,
        "text": """{fiche}Maintenant, termine les questions 4 à 7 de ta fiche et rassemble tes idées en une phrase. {modele}Tu peux partir de ce modèle : {qui}“J’aide [qui] {pb}à [résoudre quel problème] {res}pour [quel résultat], {comment}grâce à [mon approche].”

{exemple}Pour notre exemple, ça pourrait donner : {e1}“J’aide les débutantes qui viennent d’acheter leur machine à coudre {e2}à la prendre en main {e3}et à réaliser leur première pochette {e4}grâce à des ateliers en visio et à un patron guidé.”

{voix}Lis ta phrase à voix haute. {comprendre}Est-ce qu’une personne qui découvre ton projet peut comprendre {k1}à qui tu t’adresses, {k2}ce que tu proposes {k3}et ce que ça lui permettra de faire ? {hesitation}S’il te reste une hésitation sur le format, le prix ou le résultat, note-la sur ta fiche pour qu’on puisse en parler ensemble.""",
    },
]
FINAL_HOLD = 9.0   # écran final « Complète les questions 4 à 7… »

TOKEN = re.compile(r"\{(\w+)\}|(\n\s*\n)|([^\s{]+)")


def timeline():
    cues, sheet = {}, []
    t = 0.0
    for sec in SECTIONS:
        start = t
        t += sec["lead"]
        cues[f"{sec['id']}.start"] = round(start, 2)
        cues[f"{sec['id']}.speech"] = round(t, 2)
        paras, cur = [], {"t": t, "words": []}
        bold = 0
        for m in TOKEN.finditer(sec["text"]):
            name, para, word = m.groups()
            if name:
                cues[f"{sec['id']}.{name}"] = round(t, 2)
                bold = 3
            elif para:
                t += PARA
                paras.append(cur)
                cur = {"t": t, "words": []}
            else:
                if bold:
                    cur["words"].append("<b>" + word + "</b>")
                    bold = 0 if word[-1] in ",;:.?!…”" else bold - 1
                else:
                    cur["words"].append(word)
                t += WORD
                if word[-1] in ",;:":
                    t += COMMA
                elif word[-1] in ".?!…”" or word.endswith("…”"):
                    t += STOP
        paras.append(cur)
        cues[f"{sec['id']}.speechEnd"] = round(t, 2)
        t += sec["tail"]
        cues[f"{sec['id']}.end"] = round(t, 2)
        sheet.append((sec, start, paras, cues[f"{sec['id']}.speechEnd"]))
    cues["final.start"] = round(t - SECTIONS[-1]["tail"] + 0.6, 2)
    t = cues["final.start"] + FINAL_HOLD
    cues["video.end"] = round(t, 2)
    return cues, sheet


def mmss(s):
    s = max(0, s)
    return f"{int(s // 60)}:{s % 60:04.1f}"


def main():
    cues, sheet = timeline()
    (ROOT / "src" / "cues.js").write_text(
        "// Généré par tools/cues.py — ne pas modifier à la main\n"
        f"window.CUES = {json.dumps(cues, indent=1)};\n", encoding="utf-8")

    out = ["# Calage de la voix off — « Construis ta première offre digitale »", "",
           f"Durée totale de la vidéo : **{mmss(cues['video.end'])}**.", "",
           "Chaque paragraphe commence au minutage indiqué. Les éléments à l’écran "
           "apparaissent sur les mots en **gras**. Si ta lecture est un peu plus lente "
           "ou plus rapide, ce n’est pas grave : il y a un temps de respiration à la fin "
           "de chaque partie. Pour un calage parfait, voir `README.md` (régler le "
           "minutage sur ton enregistrement).", ""]
    for sec, start, paras, end in sheet:
        out.append(f"## {sec['num']}. {sec['title']} — {mmss(start)} à {mmss(cues[sec['id'] + '.end'])}")
        out.append("")
        for p in paras:
            out.append(f"**[{mmss(p['t'])}]** " + " ".join(p["words"]).replace("</b> <b>", " ").replace("<b>", "**").replace("</b>", "**"))
            out.append("")
        out.append(f"_Fin de la voix off vers {mmss(end)}._")
        out.append("")
    out.append(f"## Écran final — {mmss(cues['final.start'])} à {mmss(cues['video.end'])}")
    out.append("")
    out.append("Pas de voix off : l’écran « Complète les questions 4 à 7 et écris ton offre en une phrase » reste affiché.")
    (ROOT / "docs" / "calage-voix-off.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    for sec, start, _, end in sheet:
        print(f"{sec['id']}: {mmss(start)} speech→{mmss(end)} end {mmss(cues[sec['id'] + '.end'])}")
    print("final", mmss(cues["final.start"]), "video end", mmss(cues["video.end"]))


if __name__ == "__main__":
    main()
