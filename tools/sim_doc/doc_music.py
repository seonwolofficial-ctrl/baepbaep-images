"""뱁뱁이 다큐 소리: 우주 저음 + 뱁뱁이 전자음 목소리 + 효과음 + 마지막 오르골. 샘플·기존 곡 없음, 전부 합성.
'띵' 효과음은 쓰지 않는다. 내레이터는 소리 없이 자막만.
사용: python3 doc_music.py <출력.wav> <timeline.json>
"""
import sys, json, wave
import numpy as np
from scipy.signal import butter, sosfilt

TL = json.load(open(sys.argv[2]))
SR, DUR = 44100, float(TL['dur'])
N = int(SR * DUR)
mix = np.zeros(N)
rng = np.random.default_rng(3)
T = lambda d: np.arange(int(d * SR)) / SR

def put(t, sig, g=1.0):
    i = int(t * SR)
    if i >= N:
        return
    sig = sig[: N - i]
    mix[i:i + len(sig)] += sig * g

def env(n, a=0.005, r=0.05):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e

def lp(x, f, order=2):
    return sosfilt(butter(order, f, 'low', fs=SR, output='sos'), x)

def bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)

def osc(freqs, kind='sine'):
    ph = 2 * np.pi * np.cumsum(freqs) / SR
    if kind == 'square':
        return np.sign(np.sin(ph)) * 0.6
    if kind == 'tri':
        return 2 / np.pi * np.arcsin(np.sin(ph))
    return np.sin(ph)

# ---------- 뱁뱁이 전자음 목소리 ----------
def baep_syl(f0, dur, shape='flat', whisper=False, soft=False):
    n = int(dur * SR); t = np.arange(n) / SR
    # 'ㅂ' 느낌: 시작에서 음이 살짝 높았다가 내려앉음, 'ㅂ' 받침: 끝을 짧게 닫음
    f = f0 * (1 + 0.28 * np.exp(-t / 0.012))
    if shape == 'up':
        f *= 1 + 0.35 * (t / dur) ** 2
    elif shape == 'down':
        f *= 1 - 0.22 * (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.22 * np.sin(3 * ph) + 0.08 * np.sign(np.sin(ph))
    s = bp(s, 500, 3800) * 1.6 + 0.35 * s
    if whisper:
        nz = bp(rng.standard_normal(n), 1500, 6000) * 0.6
        s = 0.35 * s + nz
    e = np.minimum(1, t / 0.006) * np.minimum(1, (dur - t) / (0.035 if soft else 0.012))
    e *= 1 - 0.25 * (t / dur)
    return s * e

MOODS = {  # 기본 음높이, 한 음절 길이, 음절 간격
    'surprise': (980, 0.10, 0.03), 'down': (620, 0.22, 0.06), 'question': (720, 0.20, 0.06),
    'excited': (900, 0.085, 0.025), 'whisper': (760, 0.11, 0.05), 'warm': (680, 0.17, 0.08)}

def baep(t0, text, mood):
    f0, d, gap = MOODS[mood]
    t = t0
    groups = text.replace('…', '...').split(' ')
    for gi, g in enumerate(groups):
        n = g.count('뱁')
        end_q, end_ex, end_dot = g.endswith('?') or '?' in g, '!' in g, '.' in g
        for k in range(n):
            last = k == n - 1 and gi == len(groups) - 1
            ff = f0 * (1 + 0.04 * ((k * 7) % 3 - 1))           # 음절마다 살짝 다른 높이
            shape = 'flat'; dd = d
            if last and end_q:
                shape = 'up'; dd = d * 1.3
            elif last and end_dot:
                shape = 'down'; dd = d * 1.4
            elif last and end_ex:
                ff *= 1.12
            if mood == 'surprise' and last:
                shape = 'up'
            put(t, baep_syl(ff, dd, shape, whisper=mood == 'whisper', soft=mood in ('warm', 'down')),
                0.26 if mood == 'whisper' else 0.32)
            t += dd + gap
        t += gap * 2.5

# ---------- 효과음 ----------
def noise(d):
    return rng.standard_normal(int(d * SR))

def fx(e):
    t0, k = e['t'], e['kind']
    if k == 'glitch':
        d = e['dur']; t = t0
        while t < t0 + d:
            seg = rng.uniform(0.02, 0.07)
            x = noise(seg)
            x = np.round(x * 3) / 3                               # 거친 비트크러시
            x = bp(x, rng.uniform(300, 1500), rng.uniform(2500, 7000))
            if rng.random() < 0.5:
                x += osc(np.full(len(x), rng.uniform(200, 1800)), 'square') * 0.5
            put(t, x * env(len(x), 0.001, 0.005), 0.16)
            t += seg + rng.uniform(0, 0.03)
    elif k == 'hit_low':
        tt = T(1.8); f = 70 * np.exp(-tt * 1.2) + 30
        s = osc(f) * np.exp(-tt * 1.6) + lp(noise(1.8), 300) * np.exp(-tt * 5) * 0.4
        put(t0, s, 0.55)
    elif k == 'pop':
        tt = T(0.09); s = osc(450 + 900 * tt / 0.09) * env(len(tt), 0.002, 0.03)
        put(t0, s, 0.22)
    elif k == 'tick':
        n_ = e['n']; f = {2: 1200, 4: 1500, 8: 1900}.get(n_, 1300)
        for j in range(min(n_, 4)):
            tt = T(0.04); s = osc(np.full(len(tt), f)) * np.exp(-tt * 90)
            put(t0 + j * 0.05, s + bp(noise(0.04), 2000, 8000) * np.exp(-tt * 200) * 0.3, 0.2)
    elif k == 'blink':
        for j in range(3):
            tt = T(0.08); s = osc(np.full(len(tt), 660), 'tri') * env(len(tt), 0.003, 0.04)
            put(t0 + j * 0.25, s, 0.12)
    elif k in ('whoosh', 'whoosh_down'):
        d = e['dur']; x = noise(d); out = np.zeros_like(x); m = 24; L = len(x) // m + 1
        for j in range(m):
            fr = j / (m - 1)
            fr = fr if k == 'whoosh' else 1 - fr
            c = 300 + 5000 * fr ** 1.5
            seg = x[j * L:(j + 1) * L]
            if len(seg):
                out[j * L:(j + 1) * L] = bp(seg, c * 0.6, min(c * 1.6, 18000))
        e_ = np.sin(np.linspace(0, np.pi, len(x))) ** 1.2
        put(t0, out * e_, 0.22)
    elif k == 'pyo':
        idx = round((t0 - 14.25) / 0.35)
        tt = T(0.11); f = (500 + idx * 140) * (1 + 1.4 * tt / 0.11)
        put(t0, osc(f, 'square') * env(len(tt), 0.002, 0.03), 0.13)
    elif k == 'clock':
        for j in range(2):
            tt = T(0.07); put(t0 + j * 0.12, osc(np.full(len(tt), 1760), 'square') * env(len(tt), 0.002, 0.01), 0.07)
    elif k == 'run':
        d = e['dur']; t = t0
        while t < t0 + d:
            tt = T(0.03)
            put(t, lp(noise(0.03), 1800) * np.exp(-tt * 150), 0.22)
            t += 1 / 9
    elif k == 'rise':
        d = e['dur']; tt = T(d); f = 70 + 650 * (tt / d) ** 1.6
        f *= 1 + 0.02 * np.sin(2 * np.pi * 18 * tt)
        s = lp(osc(f, 'square'), 2500) * np.minimum(1, tt / 0.3)
        put(t0, s, 0.06)
        tail = T(0.6); put(t0 + d, lp(osc(np.full(len(tail), f[-1] * (1 + 0.03 * np.sin(2 * np.pi * 30 * tail))), 'square'), 2500) * np.linspace(1, 0.3, len(tail)), 0.06)
    elif k == 'beep':
        tt = T(0.16); put(t0, osc(np.full(len(tt), 1040), 'square') * env(len(tt), 0.002, 0.01), 0.12)
    elif k in ('thud', 'stamp'):
        tt = T(0.7); f = 95 * np.exp(-tt * 6) + 45
        s = osc(f) * np.exp(-tt * 7) + lp(noise(0.7), 600) * np.exp(-tt * 25) * 0.7
        put(t0, s, 0.65)
        if k == 'stamp':
            put(t0, bp(noise(0.05), 1500, 6000) * np.exp(-T(0.05) * 80), 0.35)
    elif k == 'stars':
        for j, f in enumerate([2093, 2637, 3136, 2637, 2093, 2637]):
            tt = T(0.12); put(t0 + j * 0.2, osc(np.full(len(tt), f)) * np.exp(-tt * 30), 0.05)
    elif k == 'ddiriri':
        notes = [(784, 0.14), (659, 0.14), (523, 0.55)]
        t = t0
        for f, d in notes:
            tt = T(d); ff = np.full(len(tt), f)
            if d > 0.3:
                ff = f * (1 + 0.025 * np.sin(2 * np.pi * 6 * tt)) * (1 - 0.04 * tt / d)
            put(t, lp(osc(ff, 'square'), 3500) * env(len(tt), 0.004, 0.06), 0.11)
            t += d
    elif k == 'fall':                                   # 삐유웅 (김빠지는 소리)
        tt = T(0.7); f = 1400 * np.exp(-tt * 2.6) + 180
        put(t0, lp(osc(f * (1 + 0.03 * np.sin(2 * np.pi * 9 * tt)), 'tri'), 4000) * env(len(tt), 0.005, 0.15), 0.16)
    elif k == 'cut':
        put(t0 - 0.05, lp(noise(0.12), 900) * np.sin(np.linspace(0, np.pi, int(0.12 * SR))), 0.05)

# ---------- 우주 저음 (0~43.6, 로또 방에서는 작게) ----------
WARM_T = next(e['t'] for e in TL['events'] if e['kind'] == 'warm_in')
tt = np.arange(int(WARM_T * SR) + SR) / SR
drone = (np.sin(2 * np.pi * 55 * tt) * 0.5 + np.sin(2 * np.pi * 82.4 * tt + 1) * 0.3
         + np.sin(2 * np.pi * 110.3 * tt) * 0.18 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * tt)))
air = lp(rng.standard_normal(len(tt)), 700) * 0.25 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * tt + 2))
dr = (drone + air) * np.minimum(1, tt / 1.0)
dr[-SR:] *= np.linspace(1, 0, SR)
dgain = np.ones(len(dr))
for a, b, g in [(26.6, 36.2, 0.55)]:
    dgain[int(a * SR):int(b * SR)] = g
put(0, dr * dgain, 0.12)

# ---------- 마지막 오르골 (새 멜로디, 3/4박자 느리게) ----------
def musicbox(freq, dur=2.4):
    t = T(dur)
    s = (np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.9) + 0.4 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t / 0.45)
         + 0.18 * np.sin(2 * np.pi * freq * 3.01 * t + 1) * np.exp(-t / 0.2))
    return s * np.minimum(1, t / 0.002)
C5 = 523.25
fq = lambda s_: C5 * 2 ** (s_ / 12)
BEAT = 60 / 80
MEL = [[(4, 1), (7, 1), (9, 1)], [(7, 3)], [(5, 1), (4, 1), (2, 1)], [(4, 3)],
       [(4, 1), (7, 1), (12, 1)], [(11, 2), (9, 1)], [(7, 1), (5, 1), (2, 1)], [(0, 3)]]
BASS = [0, 9, 5, 7, 0, 4, 5, 0]
t0 = WARM_T + 0.3
for b, (bar, root) in enumerate(zip(MEL, BASS)):
    tb = t0 + b * 3 * BEAT
    if tb > DUR - 0.5:
        break
    bt = 0
    for s_, ln in bar:
        put(tb + bt * BEAT, musicbox(fq(s_), 3.0 if b == 7 else 2.4), 0.20)
        bt += ln
    put(tb, musicbox(fq(root - 24), 2.4), 0.14)
    put(tb + BEAT, musicbox(fq(root - 12 + 4 if root in (0, 5, 7) else root - 12 + 3), 1.4), 0.06)
    put(tb + 2 * BEAT, musicbox(fq(root - 12 + 7), 1.4), 0.06)

for e in TL['events']:
    if e['kind'] == 'baep':
        baep(e['t'], e['text'], e['mood'])
    else:
        fx(e)

# 정적: 모든 소리를 끊는다 (로또 "(이미 꽝임)" 직전)
for e in TL['events']:
    if e['kind'] == 'silence':
        a, b = int(e['t'] * SR), int((e['t'] + e['dur']) * SR)
        mix[a - 600:a] *= np.linspace(1, 0, 600)
        mix[a:b] = 0

mix[-int(1.5 * SR):] *= np.linspace(1, 0, int(1.5 * SR)) ** 1.5
pk = np.max(np.abs(mix)); mix = np.tanh(mix / pk * 1.3) / np.tanh(1.3) * 0.89
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
print('ok', DUR)
