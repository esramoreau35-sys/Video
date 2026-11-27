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

La voix est générée avec **Kokoro** (modèle libre, voix française féminine `ff_siwis`), abaissée de 2,5 demi-tons (timbre préservé) pour se rapprocher de la voix de la première vidéo, à un débit posé (vitesse 0,74) avec de vraies respirations entre les phrases. Chaque phrase est générée séparément, puis toutes les animations sont recalées sur la durée réelle de la voix : chaque élément apparaît juste avant le mot qui lui correspond.

## Durée et découpage

6 min 24 au total :

1. Repars de ta niche : 0:00 à 0:49 (écran titre muet pendant les 3 premières secondes)
2. Définis le résultat : 0:49 à 1:44
3. Explique ta méthode et ce qui la distingue : 1:44 à 2:56
4. Choisis le format et ce qui est inclus : 2:56 à 4:10
5. Pose un premier prix : 4:10 à 5:11
6. Résume ton offre en une phrase : 5:11 à 6:15, puis l’écran final reste affiché 9 secondes

## Modifier et reconstruire

- Texte de la voix off : dans `tools/cues.py` (les repères `{nom}` marquent le mot qui déclenche un élément à l’écran).
- Débit, hauteur et pauses de la voix : `SPEED`, `PITCH_SEMITONES`, `GAP_SENT`, `GAP_PARA` dans `tools/voice.py`.
- Puis `./build.sh` (il faut ffmpeg, Python 3 avec numpy, soundfile et kokoro-onnx, les fichiers du modèle Kokoro dans `.models/`, Node.js et Playwright avec Chromium).

Pour enregistrer ta propre voix à la place, lance `python3 tools/cues.py` (minutage estimé) au lieu de `tools/voice.py` dans `build.sh`, puis enregistre en suivant `docs/calage-voix-off.md`.

L’animation se trouve dans `src/index.html`, les couleurs dans `src/style.css` et le moteur dans `src/engine.js`. Pour la revoir en direct dans un navigateur, ouvre `src/index.html?play`.

## Consigne à coller sous la vidéo dans Skool

> Reprends les réponses de la première vidéo, puis complète les questions 4 à 7 de la fiche « Définir exactement mon offre ». Précise le résultat que ta cliente pourra obtenir, ta façon de l’aider, ce qui est inclus, le format en ligne et le tarif envisagé. Termine en écrivant ton offre en une phrase.
>
> Quand ta fiche est prête, passe à la leçon « Envoie-moi ta fiche ».

---

# Module 2 · Construis ta première offre digitale (version sans voix)

Vidéo de **L’Élan by Esra** pour le module 2 (semaine 2) sur Skool : 16:9, 1920×1080, 30 i/s, **3 min 00**, sans voix off ni musique.

| Fichier | À quoi il sert |
|---|---|
| `output/module2/construis-ta-premiere-offre-digitale-module2.mp4` | La vidéo finale à publier. |
| `output/module2/video_sans_son.mp4` | La même vidéo, complètement muette. |
| `output/module2/effets_sonores.wav` | La piste des effets seule. |
| `output/module2/miniature.png` | Une image de l’écran titre, utilisable comme miniature. |

Les 7 effets sonores, tous discrets, avec du silence entre eux : pop de la pastille (0:00), clic de la carte « Son problème » (0:19), pop de la pochette (0:38), pop de la bulle « Qu’est-ce qui distingue ton approche ? » (1:13), clic sur la dernière coche (1:42), crayon sur « Mon tarif envisagé » (2:07), dernier clic (2:48). L’écran final reste fixe de 2:50 à 3:00.

Pour modifier : les textes et le minutage (en secondes, attributs `data-in` / `data-out`) sont dans `module2/index.html`, les couleurs dans `module2/style.css`. Pour la revoir en direct : `module2/index.html?play`. Pour reconstruire : `./module2/build.sh`.
