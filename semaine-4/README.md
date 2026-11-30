# Semaine 4 · Ton planning réutilisable

Vidéo de 40 s en 16:9 (1920×1080, 30 i/s) pour **L’Élan by Esra** sur Skool. Elle reprend la charte des autres modules. Elle n’a ni voix off ni musique, seulement quelques petits effets « pop », « clic » et « whoosh ».

| Fichier | À quoi il sert |
|---|---|
| `output/semaine-4-ton-planning-reutilisable.mp4` | La vidéo avec les petits effets sonores, à monter avec ta voix. |
| `output/video_sans_son.mp4` | La même vidéo sans aucun son. |
| `output/effets_sonores.wav` | La piste des effets seule, calée sur la vidéo. |
| `voix-off-a-lire.pdf` | Le texte de la voix off à lire, phrase par phrase, avec le minutage. |

## Découpage

| Temps | Texte à l’écran | Ce qu’on voit |
|---|---|---|
| 0–7 s | Semaine 4 · Ton planning **réutilisable** | Un agenda rose s’ouvre sur la vue de la semaine, puis prend tout l’écran. |
| 7–17 s | Combien de **temps** as-tu cette semaine ? | Les blocs « Formation » (9h–17h) se placent. Des créneaux apparaissent tôt le matin (Mar 6h30, Sam 9h) et le soir (Lun et Jeu à 20h). Le compteur monte à **5 h**. |
| 17–30 s | Choisis **quoi faire** sur chaque créneau | Un curseur fait glisser 4 cartes dans l’agenda : comptes → Lun soir, vidéo → Mar matin, Instagram ou Facebook → Jeu soir, offre digitale → Sam matin. |
| 30–40 s | Envoie-moi ton **premier planning** sous **24 h** | Une grande coche apparaît sur le planning rempli, avec la carte « sous 24 h ». L’agenda passe ensuite à la semaine suivante, avec les mêmes créneaux à adapter et la pastille « Réutilise et adapte ». |

## Modifier et reconstruire

L’animation se trouve dans `index.html` et `timeline.js`. Les couleurs sont partagées avec `src/style.css`. Pour la revoir en direct, ouvre `semaine-4/index.html?play`. Pour reconstruire la vidéo, lance `./semaine-4/build.sh` (il faut Node.js, Playwright avec Chromium, ffmpeg, et Python 3 avec numpy).
