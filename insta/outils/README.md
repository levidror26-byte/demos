# Outils de l'atelier vidéo

`reel-annonce/` contient les sources du reel d'annonce du 20.12.2026. À réutiliser comme modèle pour les prochains reels :

- `reel.html` : page 1080×1920 avec une fonction `render(t)` qui dessine l'image de l'instant `t` (en secondes). Contient l'écran de fin LD Studio (logo, « Devis gratuit sur WhatsApp », madebyld.studio), les cadres téléphone / ordi / tablette et les polices de la marque.
- `render.py` : ouvre la page avec Playwright, avance le temps image par image (30 i/s), envoie des captures JPEG (qualité 92) à ffmpeg (libx264, crf 18), un fichier par scène. Les chemins `/tmp/reel/...` sont à adapter.
- `music.py` : musique synthétisée (120 BPM, la mineur), sans droits. Durée à adapter.
- `assets/`, `fonts/` : logos LD Studio, polices Cormorant Garamond et DM Sans.

Assemblage : `ffmpeg -f concat -safe 0 -i list.txt -c copy video.mp4`, puis ajout du son avec `-c:v copy`, `loudnorm=I=-14:TP=-1.5`, AAC 192k.

Pour filmer une vraie démo : servir son dossier en local (`python3 -m http.server`), l'ouvrir dans Playwright à la taille d'un téléphone (ou d'un ordi pour un site), jouer les gestes (toucher, défiler, confirmer sa venue) et capturer les images, puis les placer dans le cadre de `reel.html`.

Couleurs : vert forêt #1D3C2C, or antique #A08043, ivoire #F3EFE5.

## `reel-brit-mila/` : reel « invitation », façon enregistrement d'écran (24.12.2026)

Modèle à reprendre pour les reels d'invitation. Ce que Levi a validé le 20.12.2026 :

- **Une invitation neuve à chaque fois**, codée pour la vidéo (page locale, rien en ligne, aucun crédit). Ne pas repartir d'une démo existante : la version calquée sur une démo a été refusée.
- **L'atelier choisit lui-même le style** de l'écran d'accueil (règle du 22.12 : plus d'étape où l'on attend Levi). Il en dessine 3 vraiment différents en images fixes, garde le meilleur et note son choix dans la livraison.
- **Pas d'accroche, pas de titres, pas de zooms** : le reel est l'invitation dans un téléphone, puis l'écran de fin.
- **Des gestes de vrai pouce** (fonction `plan()` de `reel.html`) : on tire la page puis elle continue sur son élan, parfois en deux fois ; pauses de lecture de durées différentes ; appuis un peu décentrés ; frappe à rythme irrégulier. Pas de faute de frappe volontaire.
- **Écran de fin** : toujours le modèle de Levi (ornement, logo, titre hébreu + sous-titre français, catégories avec celle du jour soulignée, bouton sur deux lignes, adresse du site), aux couleurs et polices de l'invitation. Le logo est recoloré à partir du logo officiel.
- **Barre du haut du téléphone** : comme un vrai iPhone (heure en gras, cloche barrée, réseau, wifi, batterie pleine en capsule, tout en noir). Levi l'a demandé.
- **Passage en hébreu à la fin** (demande de Levi) : bouton « FR | עברית » toujours visible ; après la réponse, le pouce le touche, toute l'invitation passe en hébreu (de droite à gauche), puis trois coups de pouce rapides jusqu'en haut. L'hébreu de l'invitation est écrit par l'atelier (objet `HE` de `reel.html`). L'atelier joint une planche d'images fixes (`heproof.py`) à la livraison, et Duet la montre à Levi avec l'aperçu final, avant publication.
- **Hébreu de l'écran de fin** : seulement les textes fournis par Levi, recopiés lettre pour lettre.
- **Photos** : générées directement par l'atelier avec Higgsfield ou ElevenLabs (règle du 22.12). Muse ne fait plus de photos : il lui faut l'accord de Levi à chaque fois.

Fichiers : `reel.html` (invitation + gestes + écran de fin, `render(t)`), `wash.py` (taches d'aquarelle dessinées une fois), `render.py` (une scène par fichier), `probe.py` (écrit les instants des gestes pour la musique), `music.py` (boîte à musique de secours, calée sur ces instants). Les chemins `/tmp/brit3/...` sont à adapter.

## Images générées (règle du 22.12.2026)
- Plus aucune personne dans la boucle avant l'aperçu final : l'atelier fait tout seul. Levi n'intervient qu'à la fin, quand Duet lui montre le post avant de le programmer.
- Toute image nécessaire (photo de couverture, fond, objet, ambiance) est générée directement par l'atelier, avec Higgsfield (crédits restants, 4 crédits max par post) ou ElevenLabs (une image à la fois). On ne demande plus rien à Muse.
- Jamais d'achat de crédits avec de l'argent réel. Si les crédits sont épuisés, l'atelier fait sans photo (couverture verte ou crème) et l'écrit dans la livraison.
- Pour chaque image livrée : « Généré avec : Higgsfield / ElevenLabs », « Crédits dépensés : X », « Mention IA : oui ».
- Mêmes règles de style : pas de rendu qui fait IA ou banque d'images, pas de texte dans l'image, pas de visage reconnaissable, couleurs LD Studio.

## Couvertures (règle du 20.12.2026)
- 1080 × 1920. Tout ce qui compte tient dans le rectangle du milieu 1080 × 1440 (de y = 240 à y = 1680) : c'est ce que montre la grille du profil.
- 3 types qui tournent : vert forêt + titre or ; crème + téléphone ou fenêtre de navigateur avec la vraie capture ; photo plein cadre (générée par l'atelier) + petit titre ivoire en bas. Une photo sur trois environ, jamais deux du même type à la suite.
- Écran d'un téléphone ou d'un navigateur : toujours la vraie capture. Si une image générée (ChatGPT, Gemini) refait l'écran, on recolle la vraie capture par-dessus (déformation en perspective), sinon on y trouve de faux textes, surtout en hébreu.
- La couverture part avec la vidéo dans la livraison.
- Modèle du type vert : `couvertures/verte.html` (deux lignes de titre, sous-titre, logo ; textes passés dans l'adresse) et `couvertures/rendre.py` pour sortir le jpg. Exemple : `python3 rendre.py verte.html sortie.jpg "l1=Invitation&l2=Brit Mila&sub=français · עברית"` ; ajouter un 4e argument pour voir les limites du rectangle central.
