# Bonus premium · Vidéo 3 · Les stories, le pont vers les DM

Troisième vidéo du bonus premium Skool « Comment vendre son produit digital ? » pour **L’Élan by Esra**.
Format 16:9 (1920×1080, 30 i/s), **54 s**. Pas de voix générée ni de musique : uniquement de petits « pop » et « clic ».

| Fichier | À quoi il sert |
|---|---|
| `output/les-stories-le-pont-vers-les-dm.mp4` | La vidéo avec les effets discrets, prête pour poser ta voix. |
| `output/video_sans_son.mp4` | La même vidéo sans aucun son. |
| `output/effets_sonores.wav` | La piste des effets seule, calée sur la vidéo. |
| `output/miniature.png` | Image de l’écran titre (miniature Skool). |
| `docs/voix-off-les-stories-le-pont-vers-les-dm.pdf` | Le texte de ta voix off à lire, phrase par phrase, avec le minutage. |

## Découpage et calage de la voix off

| Temps | À l’écran | Phrase de ta voix off à caler ici |
|---|---|---|
| 0–5 s | Titre « Les stories, le pont vers les DM ». Une story s’affiche dans le téléphone, puis une bulle « Nouveau message · a répondu à ta story » apparaît à côté, reliée par un pointillé doré. | « Tes stories peuvent faire le lien entre ton contenu et une vraie discussion en DM. » |
| 5–15 s | **Story 1 · Le problème.** Texte en grand. Brouillon « Nouvelle publication » vide (pastille « Toujours vide ») et horloge qui avance de 18:00 à 21:45, « Fin de journée ». | « Dans la première story, parle d’un problème précis. Par exemple, elle veut parler de son offre, mais elle bloque chaque soir sur quoi publier. » |
| 15–28 s | **Story 2 · La preuve.** Le planning se remplit au curseur, un créneau après l’autre : Lundi · Une astuce (≈ 19 s), Mercredi · Une démo (≈ 21 s), Vendredi · Une présentation de mon offre (≈ 23 s), puis « Prêt à l’avance ». Le planning de la story se remplit en même temps. | « Dans la deuxième, montre comment ton planning l’aide à décider à l’avance. » |
| 28–38 s | **Story 3 · Le CTA.** « PLANNING » se surligne en doré (30 s). « PLANNING » s’écrit dans le champ de réponse, part à 34 s le long du pointillé et arrive dans « Messages ». | « Dans la troisième, donne-lui une action simple. “Réponds PLANNING et je t’envoie le modèle.” » |
| 38–48 s | **Le premier échange en DM.** Cliente : « PLANNING » (39 s). Esra écrit… puis envoie le modèle et « Voici le modèle 💛 Tu bloques plutôt sur les idées ou sur le temps pour tourner ? » (42 s). Repères : ① Ce que tu as promis, ② Une question sur sa situation. La cliente commence à répondre (46 s). | « Quand elle répond, envoie-lui ce que tu as promis, puis pose une question en lien avec sa situation. “Tu bloques plutôt sur les idées ou sur le temps pour tourner ?” » |
| 48–54 s | Récapitulatif : Problème → Preuve → CTA → Discussion en DM. | « Sa réponse te donne un point de départ pour continuer l’échange. » |

## Modifier et reconstruire

L’animation se trouve dans `index.html`, `style.css` et `timeline.js` (tous les instants sont en haut de `timeline.js` ou dans les attributs `data-in`).
Pour la revoir en direct, ouvre `bonus-premium-video-3/index.html?play`. Pour reconstruire la vidéo, lance `./bonus-premium-video-3/build.sh` (il faut Node.js, Playwright avec Chromium, ffmpeg, et Python 3 avec numpy).
