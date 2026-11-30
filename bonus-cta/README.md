# Bonus · Comment vendre son produit digital ? · Vidéo 2

**Écrire un CTA qui donne envie d’agir**, pour **L’Élan by Esra** sur Skool.

Vidéo 16:9 de 54 s (1920×1080, 30 i/s). Fond champagne clair, texte noir, accents dorés et cartes arrondies. « L’Élan by Esra » est en haut à gauche. Les CTA s’affichent dans des bulles de commentaire, et le mot à commenter puis le bénéfice sont surlignés en doré. La vidéo n’a ni voix générée ni musique. Elle contient seulement quelques petits effets « pop », « clic » et « tick », mixés bas.

| Fichier | À quoi il sert |
|---|---|
| `output/ecrire-un-cta-qui-donne-envie-d-agir.mp4` | La vidéo avec les petits effets sonores, prête à recevoir ta voix. |
| `output/video_sans_son.mp4` | La même vidéo sans aucun son. |
| `output/effets_sonores.wav` | La piste des effets seule, calée sur la vidéo. |
| `output/miniature.png` | Une image de la vidéo (scène du CTA désir profond). |
| `docs/voix-off-a-lire.pdf` | Le texte de ta voix off, phrase par phrase, avec le minutage et ce qui s’affiche à l’écran. |

## Déroulé écran par écran

| Temps | Texte à l’écran | Ce qu’on voit |
|---|---|---|
| 0–6 s | Écrire un CTA qui donne envie d’agir · CTA = appel à l’action | Une vidéo arrive au bout de sa barre de lecture, l’écran de fin s’affiche, puis une bulle de commentaire s’ouvre (points de saisie). |
| 6–15 s | « Commente GO et je t’explique. » puis « Commente RESSOURCE et je t’envoie ça. » puis « Qu’est-ce que je vais recevoir ? » | Les deux bulles apparaissent l’une après l’autre, puis la question s’affiche dessous. |
| 15–29 s | CTA frustration · Ce qu’elle veut changer | La 2ᵉ bulle sort. La 1ʳᵉ se transforme en : « Commente GO et je te montre comment trouver tes idées de vidéos sans passer ta soirée devant une page blanche. » **GO** est surligné à 17,6 s, puis le bénéfice à 19,4 s. Une page blanche à 23:30 se transforme ensuite en liste d’idées. La phrase reste affichée jusqu’à la fin de la scène. |
| 29–44 s | CTA désir profond · Ce qu’elle veut atteindre | La 2ᵉ bulle revient et se transforme en : « Commente RESSOURCE et je t’envoie le planning pour préparer une semaine de contenus qui présentent ton offre. » **RESSOURCE** est surligné à 32,4 s, puis le bénéfice à 34,4 s. L’aperçu « Ma semaine de contenus » (du lundi au vendredi) apparaît à 36,4 s. |
| 44–54 s | Une action claire + un bénéfice précis | Deux cartes reliées par un + : « Ce qu’elle doit faire » + « Ce qu’elle va obtenir ». L’écran reste affiché jusqu’à la fin. |

## Calage de ta voix off

| Début conseillé | Phrase |
|---|---|
| 0,5 s | À la fin de ton contenu, ton CTA indique à ton acheteuse quoi faire ensuite et ce qu’elle va y gagner. |
| 6,5 s | Si tu dis juste « Commente GO et je t’explique », elle doit deviner ce que tu vas lui expliquer. |
| 15,5 s | Pour un CTA basé sur la frustration, pars de ce qu’elle veut changer. |
| 19,5 s | Par exemple, arrêter de passer sa soirée à chercher des idées de vidéos. |
| 29,5 s | Pour un CTA basé sur le désir, montre-lui ce qu’elle veut atteindre. |
| 34,5 s | Ici, elle reçoit un planning pour préparer une semaine de contenus autour de son offre. |
| 44,5 s | Avant de publier, relis ton CTA. |
| 47,5 s | Est-ce qu’elle sait quoi faire et ce qu’elle va obtenir ? |

La première phrase est longue pour 6 s. Si tu la dis plus lentement, laisse-la déborder un peu sur les bulles, puis enchaîne avec la deuxième vers 8 ou 9 s, quand la bulle RESSOURCE apparaît.

## Modifier et reconstruire

L’animation se trouve dans `index.html` (textes et styles) et `timeline.js` (minutage, objet `T` en haut du fichier). Pour la revoir en direct, ouvre `bonus-cta/index.html?play`. Pour figer un instant, ajoute `?t=20` par exemple. Pour reconstruire la vidéo, lance `./bonus-cta/build.sh` (il faut Node.js, Playwright avec Chromium, ffmpeg, et Python 3 avec numpy).
