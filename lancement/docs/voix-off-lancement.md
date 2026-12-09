# Voix off : lancement L’Élan à 599 €

Durée totale : 34,5 s. Chaque élément arrive à l’écran au moment indiqué. Pour garder le rythme, parle sur la vidéo `output/lancement-elan-599-sans-voix.mp4` (avec un casque) en suivant les sous-titres.

| Temps | À dire | Ce qui arrive à l’écran |
|---|---|---|
| 0,2 – 5,0 s | « Mon coaching individuel est à **599 euros** au lieu de **899**, pour les **six premières**. » | 1,6 s : la carte 599 € arrive · 3,4 s : 899 € se barre · 3,9 s : 599 € passe devant (son) · 4,3 s : « Pour les 6 premières » |
| 5,2 – 11,0 s | « Moi, c’est **Esra**. Si tu veux te lancer **en ligne** mais que tu ne sais pas par où **commencer**, je t’accompagne pendant **quatre semaines**. » | 5,8 s : ton nom · 6,7 s : « te lancer en ligne » · 8,4 s : « par où commencer ? » · 9,4 s : le cadre glisse, puis « 4 semaines » |
| 11,1 – 20,0 s | « Ensemble, on clarifie **ton idée**, on construit **ton offre** et on prépare tes **premiers contenus**. » | 11,1 s : carnet · 14,6 s : fiche offre · 17,3 s : téléphone |
| 20,1 – 27,5 s | « Chaque semaine, on se retrouve **45 minutes** en visio, et tu as **un guide** pour avancer entre nos rendez-vous. » | 21,0 s : « 1 visio » · 21,8 s : « de 45 min » · 23,5 s : le guide, dont les pages s’ouvrent |
| 28,1 – 32,4 s | « Tu veux qu’on parle de **ton idée** ? Écris-moi **“ÉLAN”** en message privé. » | 28,0 s : ton visage · 29,8 s : message privé · 30,5 s : bulle ÉLAN (son) · 32,6 s : signature |

## Deux façons d’ajouter ta voix

1. **Dans CapCut.** Importe `lancement-elan-599-sans-voix.mp4`, enregistre ta voix dessus, puis baisse un peu la piste d’origine si tu veux.
2. **Mixage automatique.** Dépose ton enregistrement en WAV (34,5 s, qui commence à 0) dans `lancement/output/voix_off.wav`, puis lance `./build.sh`. La voix passe au premier plan et la musique baisse quand tu parles. Le résultat est `output/lancement-elan-599.mp4`.

Si ton débit est différent, on peut recaler les animations sur ton vrai enregistrement : les temps sont regroupés dans `SUBS` et `TL`, en haut du script de `src/index.html`.
