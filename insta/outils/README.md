# Outils de l'atelier vidéo

`reel-annonce/` contient les sources du reel d'annonce du 20.12.2026. À réutiliser comme modèle pour les prochains reels :

- `reel.html` : page 1080×1920 avec une fonction `render(t)` qui dessine l'image de l'instant `t` (en secondes). Contient l'écran de fin LD Studio (logo, « Devis gratuit sur WhatsApp », madebyld.studio), les cadres téléphone / ordi / tablette et les polices de la marque.
- `render.py` : ouvre la page avec Playwright, avance le temps image par image (30 i/s), envoie des captures JPEG (qualité 92) à ffmpeg (libx264, crf 18), un fichier par scène. Les chemins `/tmp/reel/...` sont à adapter.
- `music.py` : musique synthétisée (120 BPM, la mineur), sans droits. Durée à adapter.
- `assets/`, `fonts/` : logos LD Studio, polices Cormorant Garamond et DM Sans.

Assemblage : `ffmpeg -f concat -safe 0 -i list.txt -c copy video.mp4`, puis ajout du son avec `-c:v copy`, `loudnorm=I=-14:TP=-1.5`, AAC 192k.

Pour filmer une vraie démo : servir son dossier en local (`python3 -m http.server`), l'ouvrir dans Playwright à la taille d'un téléphone (ou d'un ordi pour un site), jouer les gestes (toucher, défiler, confirmer sa venue) et capturer les images, puis les placer dans le cadre de `reel.html`.

Couleurs : vert forêt #1D3C2C, or antique #A08043, ivoire #F3EFE5.
