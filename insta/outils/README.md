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

## `reel-agent-ia/` : reel « vraie démo filmée » (27.12.2026)

Modèle à reprendre quand il faut filmer un VRAI site en ligne dans un téléphone (pas une page codée pour la vidéo). Ici : la démo d'agent IA du site LD Studio, puis l'assistant déjà en place sur le site d'un client.

- **Rien n'est redessiné dans l'écran** : ce sont deux prises réelles, faites avec Playwright (`cap_ld.py`, `cap_em.py`). Les réponses des deux agents sont celles reçues pendant la prise. Seul ce qu'un navigateur sans écran ne montre pas est ajouté au montage : barre du haut de l'iPhone, barre d'adresse, clavier, menu du sélecteur « Activité », point du pouce.
- **Prise nette** : la page est affichée sur 780 px de large mais mise en page comme un téléphone de 390 px (balise viewport forcée, voir `commun.py`), et enregistrée image par image (`rec.py`, écran diffusé par Chromium, 60 images par seconde, avec l'heure de chaque image et de chaque geste).
- **Polices** : Google Fonts n'est pas joignable depuis l'atelier. `commun.py` sert les mêmes polices en local (paquets `@fontsource/...`, à installer avec npm dans ce dossier ; la commande est dans le fichier).
- **Gestes de vrai pouce** : appuis un peu décentrés, coups de pouce avec élan, frappe à rythme irrégulier, pas de faute de frappe. Les défilements avancent par pas d'une image du reel (`scroll.js`, partagé entre la prise et le montage) : le montage retrouve pour chaque image celle de la prise qui est à la bonne hauteur, donc pas de saccade.
- **Vitesse** : la prise de la démo passe à 1,15 fois sa vitesse dans le montage ; celle du site client est à vitesse réelle, et sa dernière image est tenue un peu moins d'une seconde pour laisser lire la réponse. Aucune attente n'est coupée.
- **Site client** : on ouvre le chat et on écrit la question AVANT de filmer, pour ne jamais montrer le haut de l'accueil ni une adresse. Une seule question par prise (c'est le vrai assistant du client). Regarder la réponse avant de livrer : pas de ville, pas d'adresse.
- **Écran de fin** : celui du reel d'annonce (logo, « Un seul studio, de A à Z. », catégories, « Devis gratuit sur WhatsApp », madebyld.studio), avec « Agents IA » souligné. Pas d'hébreu.

- **Version 2 (demande de Levi le 23.12 au soir : « on ne comprend pas que tu remplis un exemple »)** : une étiquette d'étape au-dessus du téléphone (`LABS` dans `reel.html`), le téléphone un peu plus petit pour lui faire de la place, le moment « Remplir un exemple » ralenti (cases vides, appui, cases pleines), et une **voix off** ElevenLabs (voix Hugo) qui explique chaque geste. La voix est générée en une seule prise (`voix/voix.mp3`, texte dans `voix/texte.txt`), coupée dans ses silences phrase par phrase, et chaque phrase est posée à l'instant donné par `VOIX` dans `reel.html` (`mix.py`). Les gestes de la prise sont calés sur ces phrases (table `C` de `cap_ld.py`). Leçon : sur un reel qui montre un outil, dire à l'écran ce que fait le pouce ; un petit lien touché une seconde ne se comprend pas tout seul.
- **Version 3 (même soir)** : Levi n'aimait pas la voix « Hugo - Breezy and Playful », voulait qu'on dise que la démo est sur son site, et une musique. Donc : deux voix essayées sur tout le texte (« Hugo – Punchy French Creator » et « Manon »), une phrase et deux mentions à l'écran pour madebyld.studio, et une musique avec bruitages (`music.py`, synthèse sans droits, sous la voix). **Tout le montage est calé sur la voix choisie** : `voix/decoupe.py` coupe la prise phrase par phrase et écrit `voix/<nom>.js` (durées, début de chaque mot) ; `reel.html?v=<nom>` en déduit tous les instants ; `reperes.py` les exporte pour `music.py` et `mix.py`. Changer de voix ne demande donc ni nouvelle prise des sites ni retouche à la main. Leçons : faire écouter la voix à Levi sur ses vraies phrases avant de tout monter ; dire où se trouve ce qu'on montre.

Refaire le reel : `python3 cap_ld.py` puis `python3 cap_em.py` (prises dans `prises/`, non versionnées), `python3 build_data.py` (écrit `data.js`), `python3 voix/decoupe.py resultat-elevenlabs.json <nom>` pour chaque voix, puis `sh faire.sh <nom>` qui rend les scènes, la musique et le mixage (`out/<nom>/reel-son.mp4`). `python3 stills.py 4.2,16.5,26` sort des images fixes de contrôle, `phone_png.py` le téléphone seul pour la couverture. La voix se choisit avec la variable `VOIX_NOM`.

## Images générées (règle du 22.12.2026)
- **Contrôle obligatoire de chaque image générée (24.12.2026)** : zoomer et vérifier l'anatomie avant usage : mains (5 doigts), pieds (un gauche et un droit, gros orteil côté intérieur), visages, objets en double. Le reel brit mila est parti avec deux pieds droits (photo générée) et a dû être corrigé. Au moindre doute, régénérer.
- Plus aucune personne dans la boucle avant l'aperçu final : l'atelier fait tout seul. Levi n'intervient qu'à la fin, quand Duet lui montre le post avant de le programmer.
- Toute image nécessaire (photo de couverture, fond, objet, ambiance) est générée directement par l'atelier, avec Higgsfield (crédits restants, 4 crédits max par post) ou ElevenLabs (une image à la fois). On ne demande plus rien à Muse.
- Jamais d'achat de crédits avec de l'argent réel. Si les crédits sont épuisés, l'atelier fait sans photo (couverture verte ou crème) et l'écrit dans la livraison.
- Pour chaque image livrée : « Généré avec : Higgsfield / ElevenLabs », « Crédits dépensés : X ».
- Mêmes règles de style : pas de rendu qui fait IA ou banque d'images, pas de texte dans l'image, pas de visage reconnaissable, couleurs LD Studio.

## Couvertures (règle du 20.12.2026)
- 1080 × 1920. Tout ce qui compte tient dans le rectangle du milieu 1080 × 1440 (de y = 240 à y = 1680) : c'est ce que montre la grille du profil.
- 3 types qui tournent : vert forêt + titre or ; crème + téléphone ou fenêtre de navigateur avec la vraie capture ; photo plein cadre (générée par l'atelier) + petit titre ivoire en bas. Une photo sur trois environ, jamais deux du même type à la suite.
- Écran d'un téléphone ou d'un navigateur : toujours la vraie capture. Si une image générée (ChatGPT, Gemini) refait l'écran, on recolle la vraie capture par-dessus (déformation en perspective), sinon on y trouve de faux textes, surtout en hébreu.
- La couverture part avec la vidéo dans la livraison.
- Modèle du type crème + téléphone : `couvertures/creme-telephone.html` (petit surtitre or, grand titre vert, téléphone avec la vraie capture ; textes et image passés dans l'adresse). Exemple : `python3 rendre.py creme-telephone.html sortie.jpg "img=/chemin/telephone.png&sur=La vraie démo&titre=Agent IA"`. Le png du téléphone sort de `reel-agent-ia/phone_png.py`.
- Modèle du type vert : `couvertures/verte.html` (deux lignes de titre, sous-titre, logo ; textes passés dans l'adresse) et `couvertures/rendre.py` pour sortir le jpg. Exemple : `python3 rendre.py verte.html sortie.jpg "l1=Invitation&l2=Brit Mila&sub=français · עברית"` ; ajouter un 4e argument pour voir les limites du rectangle central.

## `carrousel-invitations/` : carrousel avec de vraies captures d'invitation (29.12.2026)

Modèle à reprendre pour un carrousel 4:5 (7 images 1080 × 1350) qui montre des écrans de téléphone.

- `invitation.html` : invitation de mariage neuve, codée pour le carrousel (style « terre cuite et olivier », prénoms, date et lieu inventés, rien en ligne). Un écran 390 × 844 par état : `?s=accueil|lieu|programme|reponse&lang=fr|he&touch=x,y` (point du pouce). Barre du haut comme un vrai iPhone. Date hébraïque calculée avec deux bibliothèques (pyluach et convertdate).
- `capture.py` : sort les vraies captures (x3) dans `captures/` (non versionné). Les téléphones du carrousel n'affichent que ces captures, jamais un écran redessiné.
- `carrousel.html?n=1..7` : les 7 images. Image 1 = couverture crème + téléphone (un carrousel n'a pas de couverture à part : l'essentiel tient dans le recadrage 3:4 de la grille, `&guide=1` montre les limites). Images 2 à 6 : une bulle de message (elle épouse son texte), la réponse, puis le visuel posé juste dessous. Image 7 : fond vert, appel à l'action, logo.
- `rendre.py <dossier> [préfixe]` : sort les 7 jpg. `heproof.py sortie.jpg` : planche de relecture de l'hébreu pour l'aperçu final.
- Leçon : une image de masque CSS (`mask:url(...)`) ne se charge pas depuis un fichier local dans Chromium ; pour recolorer le sigle LD, faire un png de la bonne couleur (`assets/ld-mark-or.png`).
