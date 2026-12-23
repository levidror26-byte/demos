"""Pose la voix off sur le reel : python3 mix.py out/reel.mp4 out/reel-voix.mp4
La prise ElevenLabs (voix/voix.mp3) est coupée dans ses silences, phrase par phrase ; chaque phrase est posée à
l'instant que donne reel.html (window.VOIX). Niveau final : -14 LUFS, crête -1,5 dB, AAC 192k. L'image n'est pas réencodée."""
import asyncio, sys, subprocess, pathlib
from playwright.async_api import async_playwright
HERE=pathlib.Path(__file__).resolve().parent
src, dst = sys.argv[1], sys.argv[2]
# début et fin de chaque phrase dans la prise (s), repérés dans les silences
SEG={'s1':(0.00,3.02),'s2':(3.44,5.46),'s3':(5.82,9.08),'s4':(9.48,11.12),'s5':(11.36,12.48),'s6':(12.76,15.04),'s7':(15.32,17.28),'s8':(17.56,20.56),'s9a':(20.86,22.56),'s9b':(22.82,24.48)}
async def cues():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); pg=await b.new_page()
        await pg.goto((HERE/'reel.html').as_uri()); await pg.evaluate('window.ready')
        v=await pg.evaluate('window.VOIX'); t=await pg.evaluate('window.T.total'); await b.close(); return v,t
V,total=asyncio.run(cues())
f=[]; labels=[]
for i,(n,(a,b)) in enumerate(SEG.items()):
    a2=max(0,a-0.02); d=b+0.06-a2; ms=round(V[n]*1000)
    f.append(f"[0:a]atrim={a2}:{a2+d},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-0.04:.3f}:d=0.04,adelay={ms}:all=1[v{i}]"); labels.append(f"[v{i}]")
    print(f"{n}: {V[n]:6.2f} -> {V[n]+d:6.2f} s")
f.append("".join(labels)+f"amix=inputs={len(labels)}:normalize=0,apad=whole_dur={total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(HERE/'voix'/'voix.mp3'),'-i',src,'-filter_complex',";".join(f),'-map','1:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',dst],check=True)
print('ok',dst)
