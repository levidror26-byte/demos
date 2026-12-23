"""Musique et bruitages du reel agent IA, sans droits (synthèse, 120 BPM, la mineur), pensés pour rester SOUS une voix off.
Usage : VOIX_NOM=punchy python3 music.py   ->  out/<voix>/music.wav   (lit out/<voix>/reperes.json, écrit par reperes.py)
Les fonctions d'instruments viennent de reel-annonce/music.py."""
import os, json, pathlib
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
HERE=pathlib.Path(__file__).resolve().parent; V=os.environ.get('VOIX_NOM','punchy')
RP=json.load(open(HERE/'out'/V/'reperes.json')); T=RP['T']
DUR=T['total']
SR = 44100
N = int(SR * DUR)
L = np.zeros(N); R = np.zeros(N)
BEAT = 0.5  # 120 BPM
rng = np.random.default_rng(7)


def hz(n):  # midi -> Hz
    return 440.0 * 2 ** ((n - 69) / 12)


def add(sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N:
        return
    s = sig[: N - i] * gain
    L[i:i + len(s)] += s * np.sqrt(0.5 * (1 - pan))
    R[i:i + len(s)] += s * np.sqrt(0.5 * (1 + pan))


def env(n, a, d, sustain=0.0, rel=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * (sustain + (1 - sustain) * np.exp(-t / d))
    if rel:
        e *= np.clip((n / SR - t) / rel, 0, 1)
    return e


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "high", fs=SR, output="sos"), x)


def bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x)


# harmony: Am | F | C | G (one chord per bar of 2 s)
CHORDS = [[57, 60, 64], [53, 57, 60], [48, 55, 60, 64], [55, 59, 62]]
ROOTS = [45, 41, 36, 43]


def chord_at(t):
    return int(t // 2.0) % 4


def pad(t0, t1, gain, bright):
    n = int((t1 - t0) * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for k in range(int(np.ceil((t1 - t0) / 2.0))):
        a = k * 2.0
        seg = (t >= a) & (t < a + 2.15)
        c = CHORDS[chord_at(t0 + a)]
        tt = t[seg] - a
        s = np.zeros(seg.sum())
        for note in c:
            for det in (-0.07, 0.0, 0.08):
                f = hz(note + 12) * 2 ** (det / 12)
                s += np.sin(2 * np.pi * f * tt + rng.uniform(0, 6)) + 0.35 * np.sin(4 * np.pi * f * tt)
        e = np.minimum(1, tt / 0.35) * np.clip((2.15 - tt) / 0.3, 0, 1)
        out[seg] += s * e
    out = lp(out, bright)
    add(out * gain / 9, t0, 1.0, -0.25)
    add(out * gain / 9, t0 + 0.012, 1.0, 0.25)


def kick(t0, g=1.0):
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 48 + 90 * np.exp(-t * 30)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
    s += 0.25 * np.exp(-t * 120) * rng.standard_normal(n) * 0.3
    add(s, t0, 0.55 * g)


def clap(t0, g=1.0):
    n = int(0.3 * SR); t = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 900, 4200) * (np.exp(-t * 22) + 0.5 * np.exp(-((t - 0.012) ** 2) / 2e-6))
    add(s, t0, 0.22 * g, 0.1)


def hat(t0, g=1.0, pan=0.3):
    n = int(0.07 * SR); t = np.arange(n) / SR
    s = hp(rng.standard_normal(n), 7000) * np.exp(-t * 70)
    add(s, t0, 0.07 * g, pan)


def tick(t0, g=1.0):
    n = int(0.05 * SR); t = np.arange(n) / SR
    s = bp(rng.standard_normal(n), 2500, 6000) * np.exp(-t * 160) + 0.4 * np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 200)
    add(s, t0, 0.16 * g, 0.4)


def bass(t0, note, dur, g=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = hz(note)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.12 * np.sign(np.sin(2 * np.pi * f * t))
    s = lp(s, 700) * env(n, 0.006, 0.35, 0.5, 0.05)
    add(s, t0, 0.33 * g)


def bell(t0, note, g=1.0, pan=0.0, dur=1.6):
    n = int(dur * SR); t = np.arange(n) / SR
    f = hz(note)
    s = np.sin(2 * np.pi * f * t + 1.2 * np.sin(2 * np.pi * f * 3.5 * t) * np.exp(-t * 6)) * np.exp(-t * 3.2)
    s += 0.25 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 5)
    add(s, t0, 0.14 * g, pan)


def pop(t0, f, g=1.0):
    n = int(0.12 * SR); t = np.arange(n) / SR
    sweep = f * (1 + 0.5 * np.exp(-t * 60))
    s = np.sin(2 * np.pi * np.cumsum(sweep) / SR) * np.exp(-t * 38)
    add(s, t0, 0.22 * g)


def whoosh(t_end, length=0.55, g=1.0):
    n = int(length * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    out = np.zeros(n)
    k = 12
    for i in range(k):
        a, b = i * n // k, (i + 1) * n // k
        c = 400 + 5200 * (i / k) ** 2
        out[a:b] = bp(x, c * 0.6, min(c * 1.8, 18000))[a:b]
    out *= (t / length) ** 2.2 * np.clip((length - t) / 0.03, 0, 1)
    add(out, t_end - length, 0.16 * g, -0.2)
    add(out, t_end - length + 0.01, 0.16 * g, 0.2)


def buzz(t0):
    for k in range(2):
        n = int(0.13 * SR); t = np.arange(n) / SR
        s = lp(np.sign(np.sin(2 * np.pi * 185 * t)) + 0.6 * np.sign(np.sin(2 * np.pi * 196 * t)), 1800) * env(n, 0.004, 0.2, 0.6, 0.02)
        add(s, t0 + k * 0.17, 0.09)


def chime(t0):
    for i, nte in enumerate([72, 76, 79, 84]):
        bell(t0 + i * 0.07, nte, 1.1, -0.3 + 0.2 * i, 1.4)


def impact(t0):
    n = int(1.6 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * np.cumsum(38 + 70 * np.exp(-t * 18)) / SR) * np.exp(-t * 2.6)
    s += 0.5 * lp(rng.standard_normal(n), 1200) * np.exp(-t * 9)
    add(s, t0, 0.55)



def grid(t0, t1):          # les temps (0,5 s) compris dans une scène
    b = int(np.ceil(t0 / BEAT - 1e-6))
    while b * BEAT < t1 - 0.05:
        yield b, b * BEAT
        b += 1

d0, card, client, outro, end = T['demo0'], T['card'], T['client'], T['outro'], T['end']

# ---------- accroche : nappe sombre, un tic par temps, souffle vers le téléphone
pad(0.0, d0, 0.6, 900)
for b, t in grid(0.02, d0 - 0.3):
    tick(t + 0.02, 0.8)
whoosh(d0 + 0.05, 0.8, 0.8)

# ---------- la démo : pulsation légère (la voix parle par-dessus)
pad(d0, card, 0.7, 1400)
for b, t in grid(d0 + 0.2, card - 0.2):
    kick(t, 0.5 if b % 2 == 0 else 0.32)
    hat(t + BEAT / 2, 0.6)
    if b % 2 == 0:
        bass(t, ROOTS[chord_at(t)], 0.42, 0.6)

# ---------- la carte : la batterie s'arrête
whoosh(card + 0.05, 0.5, 0.9)
pad(card, client, 0.6, 1000)
bass(card + 0.05, 33, 1.6, 0.5)
whoosh(client + 0.05, 0.45, 0.7)

# ---------- le site du client : la pulsation reprend
pad(client, outro, 0.7, 1500)
for b, t in grid(client + 0.2, outro - 0.2):
    kick(t, 0.5 if b % 2 == 0 else 0.32)
    hat(t + BEAT / 2, 0.6)
    if b % 2 == 0:
        bass(t, ROOTS[chord_at(t)], 0.42, 0.6)

# ---------- les deux phrases : plus plein
whoosh(outro + 0.05, 0.5, 1.0)
pad(outro, end, 0.85, 2400)
for b, t in grid(outro + 0.1, end - 0.1):
    kick(t, 0.75)
    if b % 2 == 1:
        clap(t, 0.7)
    for s in range(2):
        hat(t + s * BEAT / 2, 0.5 + 0.3 * s, 0.3 if s else -0.3)
    bass(t, ROOTS[chord_at(t)], 0.3, 0.85)
    c = CHORDS[chord_at(t)]
    bell(t, c[b % len(c)] + 12, 0.4, 0.4, 0.5)
chime(RP['onFait'] + 0.05)

# ---------- écran de fin : un accord qui s'éteint
whoosh(end + 0.05, 0.5, 0.8)
pad(end, DUR, 0.7, 1800)
for i, nte in enumerate([57, 64, 69, 72, 76]):
    bell(end + 0.25 + i * 0.09, nte + 12, 0.9, -0.4 + 0.2 * i, 2.4)

# ---------- bruitages calés sur les gestes
for i, t in enumerate(RP['taps']):
    pop(t + 0.05, 980 if i % 2 == 0 else 740, 0.8)
for t in RP['keys']:
    tick(t + 0.02, 0.45)
for t in RP['answers']:
    bell(t + 0.05, 88, 1.2, 0.3, 1.2); bell(t + 0.14, 91, 1.0, 0.35, 1.2)

# ---------- sortie : fondu final, niveau de crête fixe
M = np.stack([L, R], 1)
t = np.arange(N) / SR
M *= np.clip((DUR - t) / 1.4, 0, 1)[:, None] * np.clip(t / 0.05, 0, 1)[:, None]
M = np.tanh(M * 1.1) / np.abs(np.tanh(M * 1.1)).max() * 0.85
out = HERE/'out'/V/'music.wav'
wavfile.write(out, SR, (M * 32767).astype(np.int16))
print('ok', out, f'{DUR:.1f} s')
