#!/bin/sh
# Rend le reel complet pour une voix : sh faire.sh punchy   ->  out/punchy/reel-son.mp4
# (les prises et data.js doivent exister : cap_ld.py, cap_em.py, build_data.py ; la voix : voix/decoupe.py)
set -e
cd "$(dirname "$0")"; export VOIX_NOM="${1:-punchy}"; O="out/$VOIX_NOM"
python3 reperes.py
TOT=$(python3 -c "import json;print(json.load(open('$O/reperes.json'))['T']['total'])")
python3 render.py s1 0 10 & python3 render.py s2 10 20 & wait
python3 render.py s3 20 30 & python3 render.py s4 30 "$TOT" & wait
printf "file 's1.mp4'\nfile 's2.mp4'\nfile 's3.mp4'\nfile 's4.mp4'\n" > "$O/list.txt"
ffmpeg -y -loglevel error -f concat -safe 0 -i "$O/list.txt" -c copy "$O/reel.mp4"
python3 music.py
python3 mix.py "$O/reel.mp4" "$O/reel-son.mp4"
