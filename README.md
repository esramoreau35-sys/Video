# Construis ta première offre digitale

Vidéo pédagogique de **L’Élan by Esra**, module 1 (vidéo 2) de l’accompagnement sur Skool.

## Les fichiers à utiliser

| Fichier | À quoi il sert |
|---|---|
| `output/construis-ta-premiere-offre-digitale.mp4` | La vidéo finale 16:9 (1920×1080, 30 i/s) avec la voix off générée et les petits effets sonores, sans musique. |
| `output/voix_off.wav` | La voix off seule, calée sur la vidéo. |
| `output/video_sans_son.mp4` | La même vidéo sans aucun son, si tu préfères placer les effets toi-même. |
| `output/effets_sonores.wav` | La piste des effets sonores seule (pop, clic, whoosh, ding), calée sur la vidéo. |
| `docs/calage-voix-off.md` | Le texte de la voix off avec le minutage réel de chaque paragraphe. |

## Voix off

La voix est générée avec **Kokoro** (modèle libre, voix française féminine `ff_siwis`), à un débit posé (vitesse 0,84) avec des respirations entre les phrases. Chaque phrase est générée séparément, puis toutes les animations sont recalées sur la durée réelle de la voix : chaque élément apparaît juste avant le mot qui lui correspond.

## Durée et découpage

5 min 16 au total :

1. Repars de ta niche : 0:00 à 0:40 (écran titre muet pendant les 3 premières secondes)
2. Définis le résultat : 0:40 à 1:26
3. Explique ta méthode et ce qui la distingue : 1:26 à 2:25
4. Choisis le format et ce qui est inclus : 2:25 à 3:25
5. Pose un premier prix : 3:25 à 4:15
6. Résume ton offre en une phrase : 4:15 à 5:08, puis l’écran final reste affiché 9 secondes

## Modifier et reconstruire

- Texte de la voix off : dans `tools/cues.py` (les repères `{nom}` marquent le mot qui déclenche un élément à l’écran).
- Débit et pauses de la voix : `SPEED`, `GAP_SENT`, `GAP_PARA` dans `tools/voice.py`.
- Puis `./build.sh` (il faut ffmpeg, Python 3 avec numpy, soundfile et kokoro-onnx, les fichiers du modèle Kokoro dans `.models/`, Node.js et Playwright avec Chromium).

Pour enregistrer ta propre voix à la place, lance `python3 tools/cues.py` (minutage estimé) au lieu de `tools/voice.py` dans `build.sh`, puis enregistre en suivant `docs/calage-voix-off.md`.

L’animation se trouve dans `src/index.html`, les couleurs dans `src/style.css` et le moteur dans `src/engine.js`. Pour la revoir en direct dans un navigateur, ouvre `src/index.html?play`.

## Consigne à coller sous la vidéo dans Skool

> Reprends les réponses de la première vidéo, puis complète les questions 4 à 7 de la fiche « Définir exactement mon offre ». Précise le résultat que ta cliente pourra obtenir, ta façon de l’aider, ce qui est inclus, le format en ligne et le tarif envisagé. Termine en écrivant ton offre en une phrase.
>
> Quand ta fiche est prête, passe à la leçon « Envoie-moi ta fiche ».
