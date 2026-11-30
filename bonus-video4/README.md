# Bonus · Vidéo 4 · Le setting en DM

Quatrième et dernière vidéo du bonus premium Skool **« Comment vendre son produit digital ? »** de **L’Élan by Esra**.

Format 16:9 (1920×1080, 30 i/s), **60 s**. La vidéo n’a ni voix générée ni musique, seulement des petits effets « pop » (arrivée des messages) et « clic » (cartes, surlignage). Les effets sont discrets, autour de −20 dBFS en crête.

| Fichier | À quoi il sert |
|---|---|
| `output/video-4-le-setting-en-dm.mp4` | La vidéo avec les petits effets sonores, à monter avec ta voix. |
| `output/video_sans_son.mp4` | La même vidéo sans aucun son. |
| `output/effets_sonores.wav` | La piste des effets seule, calée sur la vidéo. |

## Déroulé écran par écran

| Temps | À gauche | Dans le téléphone |
|---|---|---|
| 0–4 s | « Le setting en DM » | « Suite de la conversation », puis Esra : « Tu bloques plutôt sur les idées ou sur le temps pour tourner ? » |
| 4–9 s | 01 · « Crée du lien en rebondissant sur sa réponse » | Cliente : « Sur le temps. Je suis en formation la journée. » (« Sur le temps. » est souligné en doré à 6,3 s) |
| 9–21 s | 02 · « Découvre sa situation » ; en bas, de 19,4 à 21 s : Situation · Blocage · Motivation · Temps disponible · Attentes | Les 3 questions d’Esra arrivent une à une (10,5 s, 14,3 s, 17,9 s), chacune précédée de l’indicateur « … » |
| 22–34 s | 03 · « Donne une piste adaptée » ; carte « Reformule son blocage, puis propose une piste » à 29,6 s | Cliente (23,1 s), puis la réponse d’Esra (26,2 s) ; « un seul créneau » est surligné en doré à 28,4 s |
| 34–49 s | 04 · « Propose la suite et réponds aux hésitations » ; les 2 cartes à 35 s et 37 s ; « Une question à traiter avant la décision » à 41,6 s | Question de la cliente (40,5 s, entourée de doré), puis la réponse d’Esra (44,5 s) |
| 49–60 s | 05 · « Confirme le rendez-vous et garde le lien » ; « Contenu ciblé → Stories → Échange en DM » de 55 à 57,4 s | « Plus tard », puis le DM de confirmation (51,4 s) et un petit cœur de la cliente (53,6 s) |

## Caler ta voix off

| Temps | Phrase |
|---|---|
| 0–9 s | « Le setting en DM, c’est la discussion qui t’aide à comprendre si ton offre peut vraiment aider la personne. Rebondis sur ce qu’elle te dit, » |
| 9–22 s | « puis creuse sa situation, ce qui la bloque, ce qu’elle veut obtenir et le temps qu’elle peut y consacrer. » |
| 22–34 s | « Reformule son blocage et donne-lui une piste adaptée. » |
| 34–49 s | « Si elle est intéressée et prête à avancer, propose-lui le lien du produit ou un rendez-vous, selon son besoin. Tu peux déjà répondre à ses hésitations en DM. » |
| 49–60 s | « Si vous fixez un appel, confirme le créneau, envoie-lui une ressource utile et garde le lien jusqu’au rendez-vous. » |

## Modifier et reconstruire

Toute l’animation tient dans `index.html` : les messages et leurs instants d’apparition sont dans le tableau `FEED`, l’ouverture et la fermeture des écrans dans `S`. Pour la revoir en direct, ouvre `bonus-video4/index.html?play`. Pour reconstruire la vidéo, lance `./bonus-video4/build.sh`. Il faut Node.js, Playwright avec Chromium, ffmpeg et Python 3 avec numpy.
