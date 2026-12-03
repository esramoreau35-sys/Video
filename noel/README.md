# Vidéo face caméra · Noël 🎄 · L’Élan by Esra

Vidéo verticale (Reels / TikTok, 9:16) à tourner face caméra pour proposer le coaching en cadeau de Noël.

## Les fichiers

| Fichier | À quoi il sert |
|---|---|
| `script-face-camera.pdf` | Le texte à lire, phrase par phrase, avec le minutage et le moment où chaque texte apparaît (à imprimer ou à ouvrir sur le téléphone). |
| `incrustations/01-debut.png` | « Et si vous lui offriez le premier pas vers son projet ? » |
| `incrustations/02-milieu.png` | « 4 semaines de coaching individuel » |
| `incrustations/03-fin-prix.png` | « 599 € au lieu de 899 € · 6 premières places » |
| `incrustations/04-fin-dm.png` | « Envoyez-moi NOËL en DM 🎁 » |
| `apercu.png` | Les 4 incrustations sur un fond factice (les zones hachurées sont celles que l’interface d’Instagram ou de TikTok recouvre). |

Les PNG font 1080×1920 avec un fond transparent : dans CapCut (ou l’éditeur d’Instagram), ajoute-les en « superposition » au-dessus de ta vidéo, étire-les à la taille de l’écran, et ils tombent tout de suite au bon endroit. Le texte du début est en haut, les autres en bas, au-dessus de la légende, pour ne pas couvrir ton visage.

## Le texte et le minutage

Minutage estimé à un débit dynamique de Reel. Lu tel quel, le texte fait **environ 35 à 38 secondes** (les prix prononcés en toutes lettres sont longs). Si tu veux tenir 30 secondes pile, utilise la version courte plus bas.

| Temps | Ce que tu dis | À l’écran |
|---|---|---|
| 0:00 – 0:06 | Et si, pour Noël, vous offriez à quelqu’un le coup de pouce qui lui manque pour lancer son projet ? | **01-debut** (0:00 – 0:06) |
| 0:06 – 0:14 | Vous pensez à cette personne qui vous dit depuis des mois « J’aimerais créer mon activité en ligne, mais je ne sais pas par où commencer » ? | — |
| 0:14 – 0:17 | C’est pour elle que j’ai créé L’Élan by Esra. | — |
| 0:17 – 0:23 | Pendant quatre semaines, je l’accompagne en individuel pour clarifier son idée, construire son offre et créer ses premiers contenus. | **02-milieu** (0:17 – 0:23) |
| 0:23 – 0:30 | Pour le lancement, les six premières places sont à 599 € au lieu de 899 €. | **03-fin-prix** (0:23 – 0:30) |
| 0:30 – 0:37 | Si vous avez quelqu’un en tête, envoyez-moi NOËL en message privé et je vous explique comment lui offrir le coaching. 🎁 | **04-fin-dm** (0:30 – fin, garde-le 1 à 2 s après ta dernière phrase) |

## Version courte (≈ 30 secondes)

> Et si, pour Noël, vous offriez à quelqu’un le coup de pouce pour lancer son projet ?
>
> Vous connaissez quelqu’un qui vous dit : « J’aimerais créer mon activité en ligne, mais je ne sais pas par où commencer » ? C’est pour elle que j’ai créé L’Élan by Esra.
>
> Quatre semaines de coaching individuel pour clarifier son idée, construire son offre et créer ses premiers contenus.
>
> Les six premières places sont à 599 € au lieu de 899 €.
>
> Envoyez-moi NOËL en message privé, je vous explique comment lui offrir. 🎁

Mêmes incrustations, aux mêmes moments de la phrase (début, « quatre semaines », le prix, « envoyez-moi NOËL »).

## Conseils de tournage

- Téléphone à hauteur des yeux, en vertical, lumière face à toi (fenêtre ou lampe derrière le téléphone).
- Commence à parler dès la première image : la question d’ouverture est ce qui retient les gens.
- Petite pause avant le prix, et souris sur « envoyez-moi NOËL ».
- Garde de la place libre en haut et en bas du cadre : c’est là que tombent les textes.

## Modifier les incrustations

Les textes et couleurs sont dans `tools/noel_overlays.js`. Pour régénérer les PNG et l’aperçu : `node tools/noel_overlays.js` (il faut Node.js et Playwright avec Chromium).
