# FAQ : mon accompagnement Impulse

Vidéo verticale (9:16, 1080×1920, 30 i/s, 1 min environ) au format « FAQ » : tu parles face caméra et des cartes animées se posent par-dessus. Il y a une barre de recherche par question, des étiquettes, des mots-chocs et des sous-titres. Couleurs : rose, noir et blanc.

## Les fichiers à utiliser

| Fichier | À quoi il sert |
|---|---|
| `output/apercu.mp4` | Aperçu : les animations sur un fond qui imite ta vidéo face caméra, avec les sous-titres et les effets sonores. Il sert à voir le rythme. |
| `output/incrustations_transparentes_partie1.mov` et `_partie2.mov` | Les animations seules, sur fond **transparent**, coupées en deux moitiés (0 à 30 s, puis 30 s à la fin) car GitHub refuse les fichiers de plus de 100 Mo. Dans CapCut sur ordinateur, pose les deux bout à bout sur la piste d’incrustation, au-dessus de ta vidéo. |
| `output/incrustations_fond_vert.mp4` | La même chose sur **fond vert**. Dans CapCut (téléphone), ajoute-la en incrustation, puis applique « Supprimer l’arrière-plan → Incrustation chroma » et choisis le vert. |
| `output/effets_sonores.wav` | Les petits sons (frappe au clavier, pop, clic, whoosh, ding), calés sur les incrustations. |
| `output/fond-rose.png` | Le fond rose uni (#F9D3E3) en 1080×1920, à mettre derrière toi si tu ne filmes pas devant un mur rose. |
| `output/cartes/*.png` | Chaque carte en PNG transparent. Tu peux les poser une par une dans CapCut ou Canva si ton rythme diffère du minutage. |
| `docs/script-face-camera.pdf` | Le texte à dire face caméra, avec le minutage de chaque question et ce qui apparaît à l’écran. |

## Le look : toi sur un fond rose uni

Le style visé : une photo lumineuse, toi bien éclairée devant un fond pastel uni, en **rose clair** plutôt qu'en lilas ou en beige. Toutes les couleurs des incrustations sont choisies pour ce fond clair. Les titres sont en capitales larges et très grasses, les mots-chocs et « FAQ » en rose avec une ombre noire. Les petites mentions sont en police machine à écrire (« × prix public », « ✓ contre un témoignage »). Les sous-titres sont en serif italique noire, avec un mot-clé en rose.

Deux façons d'obtenir le fond :
- **Au tournage** : un mur, un drap ou un fond papier rose clair, avec la lumière face à toi (une fenêtre) et une tenue claire, comme le chemisier ou le blazer blanc.
- **Au montage, dans CapCut** : sélectionne ta vidéo, puis « Supprimer l'arrière-plan » → « Suppression auto ». Mets ensuite `fond-rose.png` sur la piste du dessous. Filme devant un mur uni et bien éclairé pour que le détourage soit propre.

## Comment monter

1. Filme-toi en vertical en suivant `docs/script-face-camera.pdf`. Pendant chaque barre de recherche (environ 3 s), ne dis rien : la question s’écrit, puis tu réponds juste après le flash blanc.
2. Dans CapCut, place ta vidéo, puis la piste d’incrustations au-dessus, puis `effets_sonores.wav` (volume bas).
3. Si une réponse est en avance ou en retard, coupe la piste d’incrustations à cet endroit et décale le morceau.
4. Ajoute les sous-titres automatiques de CapCut. Pour retrouver le style de l’aperçu, choisis une police serif en italique, en noir, au milieu de l’image, avec 3 ou 4 mots à la fois. Mets ensuite un mot-clé par phrase en rose (#E0127A) : les mots à colorer sont entre astérisques dans `tools/cues.py`. Les incrustations n’ont pas de sous-titres intégrés : ils ne seraient pas calés sur ta vraie voix.

## Modifier et reconstruire

- Le texte, les questions et les repères `{nom}` (le mot qui déclenche un élément) se trouvent dans `tools/cues.py`.
- Les cartes sont dans `src/index.html`, les couleurs et les positions dans `src/style.css`, le moteur dans `src/engine.js`.
- Pour revoir l’animation en direct, ouvre `src/index.html?mode=preview&play` (ou `mode=overlay`, `mode=green`).
- `./build.sh` refait tout. Il faut Python 3 avec numpy, Node.js avec Playwright et Chromium, et ffmpeg.
