# Voix off : lancement L’Élan à 599 €

Texte de la voix off. Les temps ci-dessous viennent de la maquette d’origine : dans la vidéo finale (35 s), l’animation est recalée automatiquement sur la voix générée (voir `src/voice.js`).

| Temps | À dire | Ce qui arrive à l’écran |
|---|---|---|
| 0,2 – 5,0 s | « Mon coaching individuel est à **599 euros** au lieu de **899**, pour les **six premières**. » | 1,6 s : la carte 599 € arrive · 3,4 s : 899 € se barre · 3,9 s : 599 € passe devant (son) · 4,3 s : « Pour les 6 premières » |
| 5,2 – 11,0 s | « Moi, c’est **Esra**. Si tu veux te lancer **en ligne** mais que tu ne sais pas par où **commencer**, je t’accompagne pendant **quatre semaines**. » | 5,8 s : ton nom · 6,7 s : « te lancer en ligne » · 8,4 s : « par où commencer ? » · 9,4 s : le cadre glisse, puis « 4 semaines » |
| 11,1 – 20,0 s | « Ensemble, on clarifie **ton idée**, on construit **ton offre** et on prépare tes **premiers contenus**. » | 11,1 s : carnet · 14,6 s : fiche offre · 17,3 s : téléphone |
| 20,1 – 27,5 s | « Chaque semaine, on se retrouve **45 minutes** en visio, et tu as **un guide** pour avancer entre nos rendez-vous. » | 21,0 s : « 1 visio » · 21,8 s : « de 45 min » · 23,5 s : le guide, dont les pages s’ouvrent |
| 28,1 – 32,4 s | « Tu veux qu’on parle de **ton idée** ? Écris-moi **“ÉLAN”** en message privé. » | 28,0 s : ton visage · 29,8 s : message privé · 30,5 s : bulle ÉLAN (son) · 32,6 s : signature |

## Remplacer la voix générée par la tienne

Enregistre ce texte, remplace `output/voix_off.wav`, mets dans `src/voice.js` le début et la fin de chaque sous-titre de ton enregistrement, puis lance `SKIP_TTS=1 ./build.sh`. Les animations se recalent toutes seules sur ta voix.
