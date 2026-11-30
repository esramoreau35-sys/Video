# Comment vendre ton produit digital ? (bonus premium, vidéo 1)

Vidéo du bonus premium Skool de **L’Élan by Esra**. Format 16:9 (1920×1080, 30 i/s), durée 54,5 s.
Palette du bonus premium : fond champagne clair, texte noir, accents dorés, cartes arrondies.
Il n’y a ni voix générée ni musique, seulement des effets sonores discrets (pop et clic).

## Fichiers

| Fichier | À quoi il sert |
|---|---|
| `output/comment-vendre-ton-produit-digital.mp4` | La vidéo finale avec les effets sonores. Tu poses ta voix off dessus. |
| `output/video_sans_son.mp4` | La même vidéo sans aucun son. |
| `output/effets_sonores.wav` | La piste des effets seule, calée sur la vidéo. |
| `docs/voix-off-a-lire.pdf` | Le texte de la voix off à lire, phrase par phrase, avec le minutage (PDF à imprimer). Régénéré par `python3 tools/script_pdf.py`. |
| `docs/calage-voix-off.md` | Le minutage écran par écran, avec la phrase de voix off à dire sur chaque séquence. |

## Modifier et reconstruire

- Minutage des séquences : `src/cues.js` (chaque élément est placé par rapport à ces repères).
- Textes et visuels : `src/index.html` ; couleurs : `src/style.css`.
- Reconstruire : `./build.sh` (Node + Playwright, ffmpeg, Python avec numpy).
- Aperçu d’images précises : `node tools/preview.js <dossier> 3 10 50`.
