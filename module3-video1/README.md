# Trouve une idée pour ton premier contenu

Vidéo pédagogique de **L’Élan by Esra**, module 3 (vidéo 1), pour Skool.

| Fichier | À quoi il sert |
|---|---|
| `output/trouve-une-idee-pour-ton-premier-contenu.mp4` | Vidéo finale 16:9, 1920×1080, 30 i/s, 2 min 30, avec les effets sonores seulement (ni voix off ni musique). |
| `output/video_sans_son.mp4` | La même vidéo sans aucun son. |
| `output/effets_sonores.wav` | La piste d’effets seule. |
| `output/miniature.png` | Miniature (écran titre). |

## Découpage

1. Repars de ton offre : 0:00 à 0:20 (pastille « Module 3 · Vidéo 1 », fiche « Mon offre », bulle de question)
2. Écoute les mots de ta cliente : 0:20 à 0:45 (débutante devant sa machine, bulle rose, « enfiler ma machine » souligné)
3. Repère où elle bloque : 0:45 à 1:05 (gros plan sur la bobine et le guide-fil, point d’interrogation)
4. Choisis une petite action : 1:05 à 1:30 (doigt et flèche rose qui suivent les 5 repères d’enfilage)
5. Transforme le conseil en publication : 1:30 à 2:00 (accroche puis gros plan dans une maquette de téléphone, deux cartes séparées)
6. À toi de jouer : 2:00 à 2:20 (carnet, cases cochées, idée entourée), puis écran final Problème → Pourquoi → Solution → Contenu, fixe de 2:22 à 2:30

## Effets sonores (10, espacés)

Pop : 0:00, 0:13, 0:26, 0:51, 1:33 · Clic : 1:20 (flèche au dernier repère), 2:07, 2:10, 2:16 · Crayon : 2:12 (idée entourée).

## Modifier et reconstruire

Textes et minutage : `src/index.html` (attributs `data-in` / `data-out` en secondes). Couleurs : `src/style.css`. Aperçu en direct : ouvrir `src/index.html?play`. Puis `./build.sh` (ffmpeg, Python 3 avec numpy, Node.js et Playwright avec Chromium).
