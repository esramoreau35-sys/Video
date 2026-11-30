// Repères du montage (en secondes). Modifie-les ici pour décaler une séquence entière :
// chaque élément de la page est placé par rapport à ces repères (ex. "p1+1.6").
window.CUES = {
  "intro.start": 0.0,   // Comment vendre ton produit digital ?
  "p1.start": 5.0,      // L'acheteuse intellectuelle
  "p2.start": 13.0,     // L'acheteuse qui cherche des preuves
  "p3.start": 21.0,     // L'acheteuse émotionnelle
  "roles.start": 29.0,  // Les quatre rôles de ton contenu
  "r1.start": 30.2,     // Attraction
  "r2.start": 35.6,     // Valeur
  "r3.start": 41.0,     // Connexion
  "r4.start": 46.4,     // Conversion
  "all.start": 51.8,    // les quatre cartes ensemble
  "video.end": 54.5
};
// Libellés affichés en haut à droite, par séquence
window.STEPS = [
  { from: "intro.start", label: "Introduction" },
  { from: "p1.start", label: "Les 3 acheteuses" },
  { from: "roles.start", label: "Les 4 rôles du contenu" },
];
