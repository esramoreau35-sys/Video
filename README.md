# Construis ta première offre digitale

Vidéo pédagogique de **L’Élan by Esra**, module 1 (vidéo 2) de l’accompagnement sur Skool.

## Les fichiers à utiliser

| Fichier | À quoi il sert |
|---|---|
| `output/construis-ta-premiere-offre-digitale.mp4` | La vidéo finale 16:9 (1920×1080, 30 i/s) avec la voix off générée et les petits effets sonores, sans musique. |
| `output/voix_off.wav` | La voix off seule, calée sur la vidéo. |
| `output/video_sans_son.mp4` | La même vidéo sans aucun son, si tu préfères placer les effets toi-même. |
| `output/effets_sonores.wav` | La piste des effets sonores seule (pop, clic, whoosh, ding), calée sur la vidéo. |
| `docs/voix-off-a-lire.pdf` | Le texte exact de la voix off à lire, phrase par phrase, avec le minutage de chaque phrase (PDF à imprimer). |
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

# Vidéo promo 9:16 · Offre de lancement

Vidéo verticale de 14 s pour TikTok et Instagram (Reels) : `output/promo-elan-by-esra_9x16.mp4` (1080×1920, 30 i/s, H.264 + AAC).

| Moment | À l’écran |
|---|---|
| 0 à 3 s | Portrait à droite, « Offre de lancement », « 599 € » en grand, « au lieu de 899 € » barré. Tout est visible dès la première image. |
| 3 à 10 s | Deux photos avec un léger zoom, « Moi, c’est Esra » puis « Ton projet en ligne de A à Z », bulles « Coaching individuel » et « Guide de formation inclus ». |
| 10 à 14 s | Photo au téléphone, « L’Élan by Esra », « Écris-moi ÉLAN en message privé », « Appel découverte gratuit ». |

- Sans voix : `./promo/build.sh` (textes + petits effets sonores discrets : pop, tic, whoosh, ding).
- Avec ta voix : enregistre le texte ci-dessous en partant de 0 s (11 à 13 s environ), puis `./promo/build.sh ta-voix.m4a` -> `output/promo-elan-by-esra_9x16_avec-voix.mp4`. La voix passe devant, les effets restent en dessous.

> « Offre de lancement : 599 euros au lieu de 899. Moi, c’est Esra. Je t’aide à créer ton projet en ligne de A à Z, avec un coaching individuel et un guide de formation. Écris-moi ÉLAN ! »

Repères pour caler ta voix : « Moi, c’est Esra » vers 3,3 s, « de A à Z » vers 6,6 s, « Écris-moi ÉLAN » vers 11 s.

Animation, couleurs et minutage : `promo/render.py` (constantes en haut du fichier). Les photos sont dans `promo/photos/` ; elles sont seulement recadrées, jamais retouchées.

## Version holographique

`output/promo-holo-elan-by-esra_9x16.mp4` (1080×1920, 30 i/s, 14 s). Portrait `esra-lilas.jpg` sur « Moi, c’est Esra », puis hologrammes roses : carte prix translucide, ordinateur Idée → Offre → Premier contenu avec barre de A à Z, fenêtre de visio (toi en caméra avec `esra-noir.jpg`, « Toi » en vignette), carnet qui s’ouvre avec checklist, bulle de message, et pour finir une carte « Abonne-toi » (photo ronde `esra-telephone.jpg`, @lelanbyesracoach).

- Sans voix : `./promo/build_holo.sh` · Avec ta voix (sans musique) : `./promo/build_holo.sh ta-voix.m4a`
- Calage sur la voix : repères `CUE` en haut de `promo/render_holo.py` (en secondes). Si ton enregistrement est plus lent ou plus rapide, change ces chiffres et relance.
- Autres photos ou pseudo : `PHOTO`, `CAM`, `AVATAR` et `HANDLE` dans le même fichier.
