"""「월급.py」 릴스용 소리: 코드로 합성한 8비트 배경음악 + 타자·결제 효과음. 샘플·기존 곡 없음.

사용: python3 -I music.py <출력.wav>
시간표는 reel.py와 같다(결제 7번, T_EMPTY=11.7, 끝 18.9초).
"""
import sys, wave
import numpy as np

SR = 44100
ITEMS_D = [1.4, 1.3, 1.1, 0.9, 0.9, 0.9, 1.2]
T_LOOP = 4.0
PAY_T = [T_LOOP + sum(ITEMS_D[:i]) for i in range(7)]
T_EMPTY = T_LOOP + sum(ITEMS_D)            # 11.7
T_END = T_EMPTY + 10.0                     # 21.7
T_OUT0, T_OUT1 = T_EMPTY + 1.2, T_EMPTY + 4.1
TYPING = [(2.0, 3.0, 15), (3.1, 3.8, 12), (T_EMPTY + 0.3, T_EMPTY + 1.0, 9), (T_EMPTY + 2.5, T_EMPTY + 3.9, 21),
          (T_EMPTY + 4.9, T_EMPTY + 6.1, 15), (T_EMPTY + 6.3, T_EMPTY + 7.0, 7)]
rng = np.random.default_rng(5)

N = int(T_END * SR)
bgm = np.zeros(N, np.float32)
sfx = np.zeros(N, np.float32)

def put(buf, t0, sig, gain=1.0):
    i = int(t0 * SR)
    if i >= N:
        return
    sig = sig[: N - i]
    buf[i:i + len(sig)] += sig.astype(np.float32) * gain

def tt(dur):
    return np.arange(int(dur * SR)) / SR

def shape(sig, tau, attack=0.003, release=0.008):
    n = len(sig); t = np.arange(n) / SR
    e = np.exp(-t / tau)
    e *= np.minimum(1, t / attack)
    e *= np.minimum(1, (n / SR - t) / release)
    return sig * e

def phase_of(f, dur):
    n = int(dur * SR)
    f = np.full(n, f, np.float64) if np.isscalar(f) else f
    return np.cumsum(f) / SR

def sq(f, dur, duty=0.5):
    return np.where(phase_of(f, dur) % 1 < duty, 1.0, -1.0)

def tri(f, dur):
    return 2 * np.abs(2 * (phase_of(f, dur) % 1) - 1) - 1

def sine(f, dur):
    return np.sin(2 * np.pi * phase_of(f, dur))

def noise(dur):
    return rng.uniform(-1, 1, int(dur * SR))

def semi(base, s):
    return base * 2 ** (s / 12)

def pay_index(t):
    k = -1
    for i, p in enumerate(PAY_T):
        if t >= p:
            k = i
    return k

# ---------------- 배경음악: 132BPM 16분음표 아르페지오. 결제마다 반음씩 가라앉고 악기가 빠진다 ----------------
STEP = 60 / 132 / 4
MAJ = [[0, 4, 7], [-5, -1, 2], [-3, 0, 4], [5, 9, 12]]        # C G Am F
MIN = [[0, 3, 7], [-5, -2, 2], [-4, 0, 3], [5, 8, 12]]        # Cm Gm Ab Fm
ARP = [0, 1, 2, 3, 2, 1, 2, 3]                                 # 3 = 근음 한 옥타브 위
i = 0
while i * STEP < T_EMPTY:
    t = i * STEP
    k = pay_index(t)
    chord = (MAJ if k < 1 else MIN)[(i // 8) % 4]
    trans = 0 if k < 0 else -(k + 1)
    mult, vol = 1.0, 1.0
    if k == 6:                                                  # 배달 ×11: 전원이 꺼지듯 음이 주저앉는다
        p = min(1.0, (t - PAY_T[6]) / 1.15)
        mult, vol = 2 ** (-2.6 * p), (1 - p) ** 0.8
    a = ARP[i % 8]
    note = chord[0] + 12 if a == 3 else chord[a]
    lead_on = (k <= 2) or (k in (3, 4) and i % 2 == 0) or (k == 5 and i % 4 == 0) or (k == 6 and i % 2 == 0)
    if lead_on:
        f = semi(523.25, note + trans) * mult
        dur = STEP * (0.9 if k <= 2 else 1.7)
        put(bgm, t, shape(sq(f, dur, 0.25 if k < 1 else 0.5), 0.09 if k <= 2 else 0.16), 0.15 * vol)
    if i % 4 == 0 or (i % 4 == 2 and k <= 3):
        f = semi(130.81, chord[0] + trans) * mult
        put(bgm, t, shape(tri(f, STEP * 1.8), 0.16), 0.34 * vol)
    if i % 4 == 2 and k <= 3:
        put(bgm, t, shape(noise(0.03), 0.012), 0.07)
    if i % 8 == 0 and k <= 4:
        put(bgm, t, shape(sine(np.linspace(120, 48, int(0.09 * SR)), 0.09), 0.05), 0.42)
    i += 1

# ---------------- 효과음 ----------------
# 0초: 입금 "띠리링"
for j, s in enumerate([4, 9, 13, 16]):
    put(sfx, 0.02 + j * 0.055, shape(sq(semi(1046.5, s), 0.16, 0.25), 0.07), 0.20)

# 타자 소리: 글자 하나에 딸깍 한 번
for a, b, n in TYPING:
    for j in range(n):
        tk = a + (b - a) * j / n + rng.uniform(-0.008, 0.008)
        click = np.diff(noise(0.014), prepend=0)
        click = shape(click, 0.004, attack=0.0005) * 0.5
        blip = shape(sine(rng.uniform(1700, 2500), 0.012), 0.004) * 0.35
        put(sfx, tk, click, 0.55)
        put(sfx, tk, blip, 0.55)

# 결제: 뚝뚝 떨어지는 삑 3개 + 쿵. 뒤로 갈수록 낮아진다
for k, pt in enumerate(PAY_T):
    base = semi(1318.5, -2 * k)
    for j, s in enumerate([0, -5, -12]):
        put(sfx, pt + j * 0.06, shape(sq(semi(base, s), 0.09, 0.5), 0.05), 0.26)
    put(sfx, pt, shape(sine(np.linspace(150, 55, int(0.14 * SR)), 0.14), 0.07), 0.55)
    put(sfx, pt, shape(noise(0.05), 0.02), 0.10)

# 0원 직전: 영혼이 빠져나가는 "휘이~"
n = int(1.0 * SR)
f = np.linspace(420, 980, n) * (1 + 0.025 * np.sin(2 * np.pi * 6 * np.arange(n) / SR))
put(sfx, T_EMPTY + 0.05, shape(sine(f, 1.0), 0.6, attack=0.08, release=0.25), 0.20)

# "0원" 출력: 낮은 오류음 두 번
for j in range(2):
    put(sfx, T_OUT0 + j * 0.17, shape(sq(98, 0.13, 0.5), 0.2), 0.24)

# "다음 월급까지 D-30": 힘없이 내려앉는 세 음
for j, (s, d) in enumerate([(0, 0.34), (-3, 0.34), (-7, 0.9)]):
    n = int(d * SR)
    vib = 1 + (0.012 * np.sin(2 * np.pi * 5.5 * np.arange(n) / SR) if j == 2 else 0)
    f = np.full(n, semi(523.25, s)) * vib
    put(sfx, T_OUT1 + j * 0.36, shape(tri(f, d), 0.9 if j == 2 else 0.4, release=0.3 if j == 2 else 0.02), 0.42)
    put(sfx, T_OUT1 + j * 0.36, shape(sq(f / 2, d, 0.25), 0.5 if j == 2 else 0.25, release=0.3 if j == 2 else 0.02), 0.07)

# 위로 주석이 다 쳐지면: 따뜻하게 올라가는 장조 네 음으로 마무리
T_WARM = T_EMPTY + 7.1
for j, s_ in enumerate([0, 4, 7, 12]):
    last = j == 3
    d = 2.0 if last else 0.30
    n = int(d * SR)
    vib = 1 + (0.008 * np.sin(2 * np.pi * 5 * np.arange(n) / SR) if last else 0)
    f = np.full(n, semi(523.25, s_)) * vib
    put(sfx, T_WARM + j * 0.2, shape(tri(f, d), 1.1 if last else 0.3, release=0.5 if last else 0.02), 0.36)
    put(sfx, T_WARM + j * 0.2, shape(sine(f * 2, d), 0.5 if last else 0.15, release=0.5 if last else 0.02), 0.08)
put(sfx, T_WARM, shape(tri(np.full(int(2.6 * SR), 130.81), 2.6), 1.4, attack=0.02, release=0.6), 0.30)
put(sfx, T_WARM + 0.6, shape(tri(np.full(int(2.0 * SR), 164.81), 2.0), 1.2, attack=0.02, release=0.6), 0.14)

# ---------------- 믹스: 배경음악은 낮은 음량으로 고정(덕킹 없음) ----------------
mix = bgm * 0.5 + sfx * 1.0
peak = float(np.abs(mix).max())
mix = mix / peak * 0.89
fade = int(0.05 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
for a, b in [(0, 2), (2, 4), (4, 8), (8, 11.7), (11.7, 15.8), (15.8, 18.7), (18.7, 21.7)]:
    seg = mix[int(a * SR):int(b * SR)]
    print(f"{a:5.1f}-{b:5.1f}s  rms {np.sqrt((seg ** 2).mean()):.3f}  peak {np.abs(seg).max():.2f}")
print("len", len(mix) / SR, "raw peak", round(peak, 2))
