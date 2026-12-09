# Vidéo de lancement : L’Élan by Esra à 599 €

Vidéo verticale 9:16 (1080×1920, 30 i/s, 35 s) pour TikTok et Instagram Reels : fond crème, noir, touches de rose poudré, cadres arrondis qui glissent, grandissent et se transforment d’une scène à l’autre.

| Fichier | À quoi il sert |
|---|---|
| `output/lancement-elan-599.mp4` | La vidéo finale (35 s) : voix off, sous-titres et sons légers sur le prix et le message final. Sans musique de fond. |
| `output/voix_off.wav` | La voix off seule. |
| `output/video_sans_son.mp4` · `output/effets_sonores.wav` | L’image sans son et les effets seuls. |
| `output/miniature.jpg` | Une image de couverture (le prix à 599 €). |
| `docs/voix-off-lancement.md` | Le texte à dire avec le minutage, et comment ajouter ta voix. |

## Déroulé (temps de la maquette, recalés sur la voix dans la vidéo finale)

1. **0 – 5 s** · Deux cartes de prix : 899 € se barre, puis 599 € passe au premier plan avec « Pour les 6 premières ».
2. **5 – 11 s** · Ton portrait entre dans un cadre arrondi, avec ton nom. Le cadre glisse ensuite à gauche pour laisser la place à « 4 semaines ».
3. **11 – 20 s** · Le même cadre passe au centre et grandit à chaque étape : un carnet pour ton idée, une fiche pour ton offre, un téléphone pour tes premiers contenus.
4. **20 – 28 s** · Le cadre devient la carte « 1 visio de 45 min par semaine ». La carte du guide arrive à côté et ses pages s’ouvrent. On y lit « Ton guide de formation ».
5. **Fin** · Retour sur ton visage, la bulle « ÉLAN » en message privé, puis la signature L’Élan by Esra.

Les sous-titres restent entre 1290 et 1440 px de hauteur, au-dessus des boutons de TikTok et d’Instagram.

## Voix off

Voix générée avec **Kokoro** (voix française `ff_siwis`), un peu abaissée (−1,5 demi-ton). Le texte est écrit directement en phonétique dans `tools/voice.py`, un morceau par sous-titre. Le script mesure ensuite le début et la fin réels de chaque morceau (`src/voice.js`), et toute l’animation est étirée pour que chaque élément arrive au moment où le mot est prononcé.

Pour mettre ta propre voix : remplace `output/voix_off.wav`, indique dans `src/voice.js` le début et la fin de chaque sous-titre dans ton enregistrement, puis lance `SKIP_TTS=1 ./build.sh`.

## Reconstruire

`./build.sh` (ffmpeg avec rubberband, Python 3 avec numpy et onnxruntime, les fichiers du modèle Kokoro dans `.models/`, Node.js et Playwright avec Chromium).

Pour revoir l’animation en direct, ouvre `src/index.html?play` dans un navigateur.
