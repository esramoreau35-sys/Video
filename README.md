# Construis ta première offre digitale

Vidéo pédagogique de **L’Élan by Esra**, module 1 (vidéo 2) de l’accompagnement sur Skool.

## Les fichiers à utiliser

| Fichier | À quoi il sert |
|---|---|
| `output/construis-ta-premiere-offre-digitale.mp4` | La vidéo finale 16:9 (1920×1080, 30 i/s), avec les petits effets sonores et sans voix ni musique. |
| `output/video_sans_son.mp4` | La même vidéo sans aucun son, si tu préfères placer les effets toi-même. |
| `output/effets_sonores.wav` | La piste des effets sonores seule (pop, clic, whoosh, ding), calée sur la vidéo. |
| `docs/calage-voix-off.md` | Ton texte de voix off avec le minutage de chaque paragraphe, pour enregistrer en suivant l’image. |

## Durée et découpage

5 min 45 au total. Les parties suivent ton plan, avec un écran de transition rose au début des parties 2 à 6 :

1. Repars de ta niche : 0:00 à 0:44 (écran titre muet pendant les 3 premières secondes)
2. Définis le résultat : 0:44 à 1:34
3. Explique ta méthode et ce qui la distingue : 1:34 à 2:38
4. Choisis le format et ce qui est inclus : 2:38 à 3:41
5. Pose un premier prix : 3:41 à 4:35
6. Résume ton offre en une phrase : 4:35 à 5:36, puis l’écran final reste affiché 9 secondes

Le minutage suppose un débit de parole naturel d’environ 145 mots par minute. Chaque élément apparaît sur le mot qui lui correspond (voir les mots en gras dans `docs/calage-voix-off.md`).

## Caler la vidéo exactement sur ton enregistrement

Les instants d’apparition sont calculés à partir du texte de la voix off (`tools/cues.py`). Si ta lecture est plus lente ou plus rapide :

1. Ajuste `WORD` (secondes par mot) ou la respiration de chaque partie (`lead`, `tail`) dans `tools/cues.py`.
2. Relance `./build.sh` (il faut ffmpeg, Python 3 avec numpy, Node.js et Playwright avec Chromium).

Toute l’animation se trouve dans `src/index.html` : les couleurs dans `src/style.css`, le moteur dans `src/engine.js`. Pour revoir la vidéo en direct dans un navigateur, ouvre `src/index.html?play`, ou `src/index.html?t=120` pour afficher l’image à 2:00.

## Consigne à coller sous la vidéo dans Skool

> Reprends les réponses de la première vidéo, puis complète les questions 4 à 7 de la fiche « Définir exactement mon offre ». Précise le résultat que ta cliente pourra obtenir, ta façon de l’aider, ce qui est inclus, le format en ligne et le tarif envisagé. Termine en écrivant ton offre en une phrase.
>
> Quand ta fiche est prête, passe à la leçon « Envoie-moi ta fiche ».
