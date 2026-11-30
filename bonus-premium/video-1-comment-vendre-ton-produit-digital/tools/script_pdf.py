#!/usr/bin/env python3
"""Fabrique le PDF du texte de la voix off : docs/voix-off-a-lire.html -> docs/voix-off-a-lire.pdf"""
import html, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
e = html.escape

# (numéro, titre, début, fin, [(minutage, phrase, repère à l'écran)])
SECTIONS = [
    (1, "Introduction", "0:00", "0:05", [
        ("0:00", "Pour vendre ton produit digital, commence par comprendre ce que ton acheteuse recherche dans ton contenu.",
         "« Comment vendre ton produit digital ? » puis « Tout commence par ton contenu »"),
    ]),
    (2, "L’acheteuse intellectuelle", "0:05", "0:13", [
        ("0:05", "L’intellectuelle a besoin de comprendre.", "Sa bulle « J’ai besoin de comprendre comment ça marche. »"),
        ("0:10", "Montre-lui comment ta méthode fonctionne.", "« Montre comment ta méthode fonctionne »"),
    ]),
    (3, "L’acheteuse qui cherche des preuves", "0:13", "0:21", [
        ("0:13", "Celle qui cherche des preuves veut voir si ça marche.", "Sa bulle « J’ai besoin de voir si ça fonctionne. »"),
        ("0:18", "Fais-lui une démo ou montre-lui un témoignage réel.", "« Démo, exemple réel ou témoignage »"),
    ]),
    (4, "L’acheteuse émotionnelle", "0:21", "0:29", [
        ("0:21", "L’émotionnelle passe plus facilement à l’action quand elle se reconnaît dans ton histoire ou tes valeurs.",
         "Sa bulle, puis « Vision • Valeurs • Histoire » à 0:26"),
    ]),
    (5, "Les quatre rôles de ton contenu", "0:29", "0:54", [
        ("0:29", "Ensuite, choisis le rôle de ta publication.", "« Les 4 rôles de ton contenu »"),
        ("0:30", "L’attraction capte l’attention,", "Carte 1 · Attraction"),
        ("0:35", "la valeur lui donne quelque chose à appliquer,", "Carte 2 · Valeur"),
        ("0:41", "la connexion crée du lien", "Carte 3 · Connexion"),
        ("0:46", "et la conversion lui propose une prochaine étape.", "Carte 4 · Conversion"),
    ]),
]

secs = []
for num, title, a, b, rows in SECTIONS:
    r = "".join(f'<div class="r"><span class="tc">{t}</span><div class="tx">{e(s)}<div class="cue">À l’écran : {e(c)}</div></div></div>' for t, s, c in rows)
    secs.append(f'<section><h2><span class="n">{num}</span>{e(title)}<span class="rg">{a} – {b}</span></h2>{r}</section>')

full = " ".join(s for _, _, _, _, rows in SECTIONS for _, s, _ in rows)

doc = f'''<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>
@page{{size:A4;margin:16mm 18mm 18mm}}
*{{box-sizing:border-box}} body{{font-family:Inter,sans-serif;color:#111;margin:0;font-size:13pt;line-height:1.5}}
.brand{{font-weight:800;font-size:11pt;display:flex;align-items:center;gap:6px}} .brand i{{width:9px;height:9px;border-radius:50%;background:#B8893B;display:inline-block}} .brand em{{font-style:normal;font-weight:500;color:#5c554c}}
h1{{font-size:26pt;line-height:1.1;letter-spacing:-.5px;margin:12px 0 4px}} h1 span{{color:#8F6624}}
.sub{{color:#5c554c;font-size:11pt;margin-bottom:12px}}
.tip{{background:#F7EFE2;border-radius:12px;padding:11px 16px;font-size:10.5pt;line-height:1.5}} .tip b{{color:#8F6624}}
section{{margin-top:18px;break-inside:avoid}}
h2{{font-size:14.5pt;margin:0 0 8px;display:flex;align-items:center;gap:10px;border-bottom:2px solid #F3E6CC;padding-bottom:7px}}
h2 .n{{background:#B8893B;color:#fff;border-radius:50%;width:26px;height:26px;display:inline-flex;align-items:center;justify-content:center;font-size:12pt;flex:none}}
h2 .rg{{margin-left:auto;font-size:10pt;font-weight:600;color:#5c554c}}
.r{{display:flex;gap:14px;padding:5px 0;break-inside:avoid}}
.tc{{flex:none;width:38px;font-size:9.5pt;font-weight:700;color:#B8893B;padding-top:3px;font-variant-numeric:tabular-nums}}
.tx{{flex:1;font-weight:600}} .cue{{font-weight:500;font-size:9.5pt;color:#8a8175;margin-top:1px}}
.full{{margin-top:20px;background:#111;color:#fff;border-radius:12px;padding:14px 18px;font-size:11.5pt;line-height:1.6;break-inside:avoid}} .full b{{color:#E8D3A8;display:block;margin-bottom:6px;font-size:10.5pt}}
</style></head><body>
<div class="brand"><i></i>L’Élan <em>by Esra</em></div>
<h1>Comment vendre ton <span>produit digital ?</span></h1>
<div class="sub">Texte de la voix off · Bonus premium · Vidéo 1 · durée 0:54</div>
<div class="tip"><b>Comment l’utiliser :</b> lis calmement, avec une courte pause entre chaque phrase. Les minutages dorés indiquent à quel moment chaque phrase commence dans la vidéo. Tu n’as pas besoin d’être à la seconde près. La ligne grise rappelle ce qui s’affiche à l’écran à ce moment-là. Les deux dernières secondes restent sans voix.</div>
{"".join(secs)}
<div class="full"><b>Le texte complet, d’une traite</b>{e(full)}</div>
</body></html>'''
out = ROOT / "docs" / "voix-off-a-lire.html"
out.write_text(doc, encoding="utf-8")
pdf = out.with_suffix(".pdf")
subprocess.run(["node", "-e", f"""
const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.goto('file://{out}');await p.evaluate(()=>document.fonts.ready);
await p.pdf({{path:'{pdf}',format:'A4',printBackground:true,preferCSSPageSize:true}});await b.close();}})();"""], check=True)
print(pdf)
