"""Music + sound design for the LD Studio reel (28 s, 120 BPM, A minor). Writes /tmp/reel/music.wav."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 44100
DUR = 28.0
N = int(SR * DUR)
BEAT = 0.5  # 120 BPM
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)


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


# ---------- 0-3 s: night, dark pad and a clock tick
pad(0.0, 3.0, 0.6, 900)
for i in range(6):
    tick(0.0 + i * BEAT + 0.02, 0.9)
whoosh(3.0, 0.8, 0.8)

# ---------- 3-12 s: agent demo
pad(3.0, 12.0, 0.75, 1400)
for b in range(int((12.0 - 3.0) / BEAT)):
    t = 3.0 + b * BEAT
    kick(t, 0.65 if b % 2 == 0 else 0.45)
    if t >= 5.0:
        hat(t + BEAT / 2, 0.8)
    if b % 2 == 0:
        bass(t, ROOTS[chord_at(t)], 0.42, 0.75)
for t, f in [(3.8, 980), (5.25, 740), (6.6, 980), (8.0, 740)]:
    pop(t, f)
bell(9.0, 88, 1.3, 0.3, 1.2); bell(9.09, 91, 1.1, 0.35, 1.2)   # card arrives
pop(10.0, 1320, 0.7)

# ---------- 12-19.5 s: studio montage, full groove
for x in (12.0, 14.5, 17.0, 19.5):
    whoosh(x, 0.5, 1.0)
pad(12.0, 19.5, 0.85, 2600)
for b in range(int((19.5 - 12.0) / BEAT)):
    t = 12.0 + b * BEAT
    kick(t, 0.9)
    if b % 2 == 1:
        clap(t)
    for s in range(4):
        hat(t + s * BEAT / 4, 0.55 + 0.45 * (s == 2), 0.3 if s % 2 else -0.3)
    bass(t, ROOTS[chord_at(t)], 0.22, 1.0)
    bass(t + 0.25, ROOTS[chord_at(t)] + 12 * (b % 4 == 3), 0.2, 0.7)
    c = CHORDS[chord_at(t)]
    bell(t, c[b % len(c)] + 12, 0.45, 0.4, 0.5)
    bell(t + 0.25, c[(b + 1) % len(c)] + 24, 0.3, -0.4, 0.4)
buzz(17.45)
chime(18.6)

# ---------- 19.5-22.5 s: "Et maintenant… des agents IA": drums out, typing ticks, impact on the reveal
pad(19.5, 22.5, 0.55, 900)
bass(19.5, 33, 1.4, 0.6)
for x in (20.3, 20.45, 20.6, 20.75, 20.9, 21.05):
    tick(x, 0.7)
impact(20.88)
for i, nte in enumerate([69, 72, 76, 81]):
    bell(20.9 + i * 0.05, nte + 12, 0.9, -0.3 + 0.2 * i, 1.8)
whoosh(22.5, 1.1, 0.9)

# ---------- 22.5-28 s: end card, warm pad and a short melody resolving on A
pad(22.5, 28.0, 0.8, 1800)
for t, nte in [(22.6, 76), (23.1, 74), (23.6, 72), (24.1, 71), (24.6, 69), (26.0, 69)]:
    bell(t, nte + 12, 0.9, 0.0, 2.4 if t > 25 else 1.6)
bass(22.5, 45, 2.0, 0.8); bass(24.5, 41, 2.0, 0.7); bass(26.5, 45, 1.5, 0.6)

# ---------- master
mix = np.stack([L, R], axis=1)
fade = np.ones(N); nf = int(1.3 * SR); fade[-nf:] = np.linspace(1, 0, nf) ** 1.5
mix *= fade[:, None]
fi = int(0.05 * SR); mix[:fi] *= np.linspace(0, 1, fi)[:, None]
mix = np.tanh(mix * 1.4) / np.tanh(1.4)
mix /= np.max(np.abs(mix)) / 0.89
wavfile.write("/tmp/reel/music.wav", SR, (mix * 32767).astype(np.int16))
print("ok", mix.shape)
