# Tester, ajuster et avancer en autonomie

Vidéo pédagogique de **L’Élan by Esra** · Module 4 — Semaine 4.

## Les fichiers à utiliser

| Fichier | À quoi il sert |
|---|---|
| `output/tester-ajuster-avancer-en-autonomie.mp4` | La vidéo finale 16:9 (1920×1080, 30 i/s, 3 min 00) avec les effets sonores discrets, sans voix off ni musique. |
| `output/video_sans_son.mp4` | La même vidéo sans aucun son. |
| `output/effets_sonores.wav` | La piste des effets seule (pop, clic, crayon), calée sur la vidéo. |
| `output/miniature.png` | Une image de l’écran titre pour la miniature. |
| `docs/voix-off-module4.pdf` | Le texte de la voix off à lire, minuté sur la vidéo (source : `docs/voix-off.html`). |

## Découpage

1. Par quoi continuer ? · 0:00 à 0:20 (pastille du module avec un pop, fiche « Mon offre », téléphone « Mon premier contenu », flèche vers « Ma prochaine action »)
2. Je choisis une question · 0:20 à 0:47 (carnet qui s’ouvre, courte séquence de couture dans un téléphone, question soulignée au crayon)
3. Je montre mon travail · 0:47 à 1:16 (message privé, question dans une bulle avec un pop, puis la réponse seule à l’écran)
4. Je décide quoi ajuster · 1:16 à 1:47 (ce que j’ai appris / ce que je change, puis avant → après avec un clic)
5. Je choisis ma prochaine action · 1:47 à 2:15 (trois cartes, créneau ajouté au calendrier avec un clic)
6. Ton plan pour les 14 prochains jours · 2:15 à 3:00 (calendrier sur deux semaines, checklist avec un clic sur la dernière coche ; écran final complet à 2:51, visible 8,5 s)

Les sons : pop à 0:00, crayon à 0:40, pop à 0:57 et 1:08, clics à 1:33, 2:05 et 2:47.

## Modifier et reconstruire

- Textes, images et minutage : `src/index.html` (chaque élément a son instant d’apparition en secondes dans `data-in`).
- Durée totale et étapes de la barre du haut : `src/cues.js`.
- Couleurs : `src/style.css` ; moteur d’animation : `src/engine.js`.
- Puis `./module4/build.sh` depuis la racine du dépôt (il faut ffmpeg, Python 3 avec numpy, Node.js et Playwright avec Chromium).

Pour revoir l’animation en direct dans un navigateur : ouvre `module4/src/index.html?play`.
