# Vidéo de lancement : L’Élan by Esra à 599 €

Vidéo verticale 9:16 (1080×1920, 30 i/s, 34,5 s) pour TikTok et Instagram Reels : fond crème, noir, touches de rose poudré, cadres arrondis qui glissent, grandissent et se transforment d’une scène à l’autre.

| Fichier | À quoi il sert |
|---|---|
| `output/lancement-elan-599-sans-voix.mp4` | La vidéo avec sous-titres, musique douce et sons légers (prix et message final), prête pour ta voix. |
| `output/video_sans_son.mp4` | La même vidéo sans aucun son. |
| `output/musique.wav` · `output/effets_sonores.wav` | La musique (générée, libre de droits) et les effets, en pistes séparées. |
| `output/miniature.jpg` | Une image de couverture (le prix à 599 €). |
| `docs/voix-off-lancement.md` | Le texte à dire avec le minutage, et comment ajouter ta voix. |

## Déroulé

1. **0 – 5 s** · Deux cartes de prix : 899 € se barre, puis 599 € passe au premier plan avec « Pour les 6 premières ».
2. **5 – 11 s** · Ton portrait entre dans un cadre arrondi, avec ton nom. Le cadre glisse ensuite à gauche pour laisser la place à « 4 semaines ».
3. **11 – 20 s** · Le même cadre passe au centre et grandit à chaque étape : un carnet pour ton idée, une fiche pour ton offre, un téléphone pour tes premiers contenus.
4. **20 – 28 s** · Le cadre devient la carte « 1 visio de 45 min par semaine ». La carte du guide arrive à côté et ses pages s’ouvrent. On y lit « Ton guide de formation ».
5. **28 – 34,5 s** · Retour sur ton visage, la bulle « ÉLAN » en message privé, puis la signature L’Élan by Esra.

Les sous-titres restent entre 1290 et 1440 px de hauteur, au-dessus des boutons de TikTok et d’Instagram.

## Reconstruire

`./build.sh` (ffmpeg, Python 3 avec numpy, Node.js et Playwright avec Chromium). Si `output/voix_off.wav` existe, ta voix est mixée au premier plan et la musique baisse sous ta voix.

Pour revoir l’animation en direct, ouvre `src/index.html?play` dans un navigateur.
