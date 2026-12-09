#!/usr/bin/env python3
"""Fiche à lire face caméra (texte + minutage) : docs/script-face-camera.html -> .pdf"""
import html
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "docs" / "minutage.json").read_text(encoding="utf-8"))
e = html.escape


def mm(s):
    return f"{int(s // 60)}:{int(s % 60):02d}"


ELEMENTS = {
    "intro": "Petit titre « L’ACCOMPAGNEMENT IMPULSE », puis « FAQ » en gros, en rose.",
    "q1": "Étiquette sur ficelle « MAMAN · ÉTUDIANTE · SALARIÉE » qui descend du haut et se balance.",
    "q2": "Mot-choc « 1 MOIS » qui traverse l’écran, puis mini-fenêtre : 4 semaines qui se cochent (Direction, Offre, Contenu, Autonomie).",
    "q3": "Carte blanche inclinée « PRIX NORMAL 899 € » (barrée), puis carte noire « LANCEMENT 599 € · 4 places ».",
    "q4": "Mot-choc « PAS DU TOUT », puis carte « PAS BESOIN DE… » : Avoir une audience / Être sûre de ton idée.",
    "fin": "Carte noire « Appel découverte » + pastille rose « GRATUIT », puis « Lien en bio ↓ ».",
}

secs = []
for s in data["sections"]:
    q = ""
    if s["question"]:
        q = (f'<div class="sb"><span class="tc">{mm(s["start"])}</span><span class="bar">⌕ {e(s["question"])}</span>'
             f'<span class="note">silence : la question s’écrit, flash blanc</span></div>')
    secs.append(f'''<section><h2>{e(s["title"])}<span class="rg">{mm(s["start"])} – {mm(s["end"])}</span></h2>{q}
<div class="r"><span class="tc">{mm(s["speech"])}</span><span class="tx">« {e(" ".join(s["text"].split()))} »</span></div>
<div class="el">À l’écran : {e(ELEMENTS[s["id"]])}</div></section>''')

doc = f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>
@page{{size:A4;margin:16mm 18mm 18mm}}
*{{box-sizing:border-box}} body{{font-family:Inter,sans-serif;color:#111;margin:0;font-size:12.5pt;line-height:1.5}}
h1{{font-size:26pt;line-height:1.1;letter-spacing:-.5px;margin:0 0 4px}} h1 span{{color:#FF2E93}}
.sub{{color:#6b6468;font-size:11pt;margin-bottom:12px}}
.tip{{background:#FFE3EF;border-radius:12px;padding:11px 15px;font-size:10.5pt;line-height:1.5}} .tip b{{color:#E0127A}}
section{{margin-top:18px;break-inside:avoid}}
h2{{font-size:14pt;margin:0 0 8px;display:flex;border-bottom:2px solid #FFE3EF;padding-bottom:6px}}
h2 .rg{{margin-left:auto;font-size:10pt;font-weight:600;color:#6b6468}}
.sb,.r{{display:flex;gap:14px;align-items:baseline;padding:4px 0}}
.tc{{flex:none;width:38px;font-size:9.5pt;font-weight:700;color:#FF2E93;font-variant-numeric:tabular-nums}}
.bar{{border:2px solid #ddd;border-radius:99px;padding:2px 14px;font-weight:600;font-size:11pt}}
.note{{font-size:9.5pt;color:#6b6468;font-style:italic}}
.tx{{flex:1;font-size:14pt;font-weight:600}}
.el{{margin:4px 0 0 52px;font-size:9.5pt;color:#6b6468}}
</style></head><body>
<h1>FAQ : mon accompagnement <span>Impulse</span></h1>
<div class="sub">Texte à dire face caméra · vidéo verticale 9:16 · durée {mm(data["end"])}</div>
<div class="tip"><b>Comment l’utiliser :</b> les minutages en rose sont ceux des incrustations. Pendant chaque barre de recherche (environ 3 secondes), ne parle pas : regarde la caméra ou fais une petite réaction, puis réponds juste après le flash blanc. Parle à un rythme naturel. Si tu vas plus vite ou plus lentement, décale la piste d’incrustations de quelques images dans CapCut, ou pose les cartes PNG une par une.</div>
{"".join(secs)}
</body></html>'''
out = ROOT / "docs" / "script-face-camera.html"
out.write_text(doc, encoding="utf-8")
js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage();"
      f"await p.goto('file://{out}');await p.evaluate(()=>document.fonts.ready);"
      f"await p.pdf({{path:'{out.with_suffix('.pdf')}',format:'A4',printBackground:true}});await b.close();}})();")
subprocess.run(["node", "-e", js], check=True)
print(out.with_suffix(".pdf"))
