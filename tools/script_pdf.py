#!/usr/bin/env python3
"""Fabrique le PDF du texte de la voix off (avec minutage) : docs/voix-off-a-lire.html -> .pdf"""
import json, sys, html
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
data = json.load(open(sys.argv[1], encoding="utf-8"))
mm = lambda s: f"{int(s // 60)}:{int(s % 60):02d}"
e = html.escape
secs = []
for s in data["sections"]:
    rows = []
    for x in s["sents"]:
        rows.append(f'<div class="r{" p" if x["para"] else ""}"><span class="tc">{mm(x["t"])}</span><span class="tx">{e(x["text"])}</span></div>')
    secs.append(f'''<section><h2><span class="n">{s["num"]}</span>{e(s["title"])}<span class="rg">{mm(s["start"])} – {mm(s["end"])}</span></h2>{"".join(rows)}</section>''')
doc = f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>
@page{{size:A4;margin:18mm 18mm 20mm}}
*{{box-sizing:border-box}} body{{font-family:Inter,sans-serif;color:#111;margin:0;font-size:12.5pt;line-height:1.55}}
.brand{{font-weight:800;font-size:11pt;display:flex;align-items:center;gap:6px}} .brand i{{width:9px;height:9px;border-radius:50%;background:#FF2E93;display:inline-block}} .brand em{{font-style:normal;font-weight:500;color:#5f5a5d}}
h1{{font-size:27pt;line-height:1.1;letter-spacing:-.5px;margin:14px 0 4px}} h1 span{{color:#FF2E93}}
.sub{{color:#5f5a5d;font-size:11.5pt;margin-bottom:14px}}
.tip{{background:#FFE3EF;border-radius:12px;padding:12px 16px;font-size:10.5pt;line-height:1.5;margin-bottom:8px}} .tip b{{color:#E0127A}}
section{{margin-top:22px}}
h2{{font-size:15pt;margin:0 0 10px;display:flex;align-items:center;gap:10px;break-after:avoid;border-bottom:2px solid #FFE3EF;padding-bottom:8px}}
h2 .n{{background:#FF2E93;color:#fff;border-radius:50%;width:26px;height:26px;display:inline-flex;align-items:center;justify-content:center;font-size:12pt;flex:none}}
h2 .rg{{margin-left:auto;font-size:10pt;font-weight:600;color:#5f5a5d}}
.r{{display:flex;gap:14px;padding:5px 0;break-inside:avoid}} .r.p{{margin-top:12px}}
.tc{{flex:none;width:40px;font-size:9.5pt;font-weight:700;color:#FF2E93;padding-top:3px;font-variant-numeric:tabular-nums}}
.tx{{flex:1}}
.end{{margin-top:22px;background:#111;color:#fff;border-radius:12px;padding:12px 16px;font-size:10.5pt;break-inside:avoid}} .end b{{color:#FF7DBA}}
</style></head><body>
<div class="brand"><i></i>L’Élan <em>by Esra</em></div>
<h1>Construis ta première <span>offre digitale</span></h1>
<div class="sub">Texte de la voix off · Module 1 · Vidéo 2 · durée {mm(data["end"])}</div>
<div class="tip"><b>Comment l’utiliser :</b> lis le texte calmement, avec une courte pause entre chaque phrase et une pause un peu plus longue quand un nouveau paragraphe commence. Les minutages en rose indiquent quand chaque phrase commence dans la vidéo sans son (<i>video_sans_son.mp4</i>) : tu peux t’en servir pour te caler, mais pas besoin d’être à la seconde près. La vidéo démarre par 3 secondes d’écran titre sans voix.</div>
{"".join(secs)}
<div class="end"><b>Écran final ({mm(data["final"])} – {mm(data["end"])}) :</b> pas de voix off. L’écran « Complète les questions 4 à 7 et écris ton offre en une phrase » reste affiché.</div>
</body></html>'''
out = ROOT / "docs" / "voix-off-a-lire.html"
out.write_text(doc, encoding="utf-8")
print(out)
