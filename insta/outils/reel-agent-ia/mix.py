"""Pose la voix off et la musique sur le reel : VOIX_NOM=punchy python3 mix.py out/punchy/reel.mp4 out/punchy/reel-son.mp4
- la prise ElevenLabs (voix/<voix>.mp3) est coupée phrase par phrase (voix/<voix>.js, écrit par voix/decoupe.py) et
  chaque phrase est posée à l'instant donné par le montage (out/<voix>/reperes.json, écrit par reperes.py) ;
- la musique (out/<voix>/music.wav, écrite par music.py) passe 11 LU sous la voix et baisse encore quand la voix parle ;
- la voix est un peu compressée ; niveau final autour de -14,5 LUFS, crête -1,5 dB, AAC 192k. L'image n'est pas réencodée."""
import os, sys, subprocess, json, re, pathlib
HERE=pathlib.Path(__file__).resolve().parent; V=os.environ.get('VOIX_NOM','punchy')
src, dst = sys.argv[1], sys.argv[2]
D=HERE/'out'/V; RP=json.load(open(D/'reperes.json')); SEG=RP['voice']['seg']; VOIX=RP['VOIX']; total=RP['T']['total']
def lufs(path):
    r=subprocess.run(['ffmpeg','-hide_banner','-i',str(path),'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',r)[-1])
f=[]; labels=[]
for i,(n,(a,b)) in enumerate(SEG.items()):
    d=b-a; ms=round(VOIX[n]*1000)
    f.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-0.04:.3f}:d=0.04,adelay={ms}:all=1[v{i}]"); labels.append(f"[v{i}]")
f.append("".join(labels)+f"amix=inputs={len(labels)}:normalize=0,acompressor=threshold=0.1:ratio=3:attack=4:release=90,apad=whole_dur={total:.3f},aresample=48000,aformat=channel_layouts=stereo[a]")
bus=D/'voix-bus.wav'
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(HERE/'voix'/f'{V}.mp3'),'-filter_complex',";".join(f),'-map','[a]',str(bus)],check=True)
gv=-14.0-lufs(bus); gm=-25.0-lufs(D/'music.wav')
fc=(f"[1:a]volume={gv:.2f}dB,asplit=2[v][vk];[2:a]aresample=48000,volume={gm:.2f}dB[m];"
    f"[m][vk]sidechaincompress=threshold=0.035:ratio=4:attack=25:release=420[md];"
    f"[v][md]amix=inputs=2:normalize=0,alimiter=limit=0.84:level=disabled[a]")
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-i',str(bus),'-i',str(D/'music.wav'),'-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',f'{total:.3f}','-movflags','+faststart',dst],check=True)
print(f'{V}: voix {gv:+.1f} dB, musique {gm:+.1f} dB, niveau final {lufs(dst):.1f} LUFS ->', dst)
