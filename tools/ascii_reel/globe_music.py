"""「christmas.py」 스노볼 릴스 소리: 오르골 음악 + 타자·실행·흔들기 효과음(코드로 합성, 새로 쓴 멜로디·샘플 없음). 36초.

3/4박자 84BPM, 16마디. 오르골 = 사인파 + 비정수배 배음(종소리) + 빠른 감쇠.
옆에 누군가 와서 앉는 13마디부터 낮은 화음(따뜻한 첼로 같은 소리)이 더해진다.
사용: python3 -I xmas_music.py <출력.wav>
"""
import sys, wave
import numpy as np

SR, DUR = 44100, 35.0
N = int(SR * DUR)
out = np.zeros(N, np.float32)
rng = np.random.default_rng(9)
BEAT = 60 / 84
T0 = 0.35
C5 = 523.25

def f(semi, base=C5):
    return base * 2 ** (semi / 12)

def put(t, sig, g):
    i = int(t * SR)
    if i >= N:
        return
    sig = sig[: N - i]
    out[i:i + len(sig)] += sig.astype(np.float32) * g

def musicbox(freq, dur=2.6, vel=1.0):
    t = np.arange(int(dur * SR)) / SR
    s = (np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.9)
         + 0.42 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t / 0.45)
         + 0.20 * np.sin(2 * np.pi * freq * 3.01 * t + 1) * np.exp(-t / 0.22)
         + 0.10 * np.sin(2 * np.pi * freq * 5.43 * t) * np.exp(-t / 0.08))
    s *= np.minimum(1, t / 0.002)
    s[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
    return s * vel

def pad(freq, dur, att=0.6):
    t = np.arange(int(dur * SR)) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 4.8 * t)
    ph = 2 * np.pi * np.cumsum(freq * vib) / SR
    s = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)
    env = np.minimum(1, t / att) * np.minimum(1, (dur - t) / 0.8)
    return s * env

# 멜로디: (반음, 박)
MEL = [[(4, 2), (7, 1)], [(12, 2), (11, 1)], [(9, 1), (7, 1), (4, 1)], [(7, 3)],
       [(5, 2), (9, 1)], [(14, 2), (12, 1)], [(11, 1), (9, 1), (5, 1)], [(7, 3)],
       [(4, 1), (5, 1), (7, 1)], [(12, 2), (16, 1)], [(14, 1), (12, 1), (9, 1)], [(7, 3)],
       [(5, 1), (4, 1), (2, 1)], [(7, 2), (-1, 1)], [(2, 1), (4, 1), (2, 1)], [(0, 3)]]
# 마디별 화음(근음 반음, 3화음)
CH = [(0, [0, 4, 7]), (4, [0, 3, 7]), (9, [0, 3, 7]), (7, [0, 4, 7]), (5, [0, 4, 7]), (2, [0, 3, 7]), (5, [0, 4, 7]), (7, [0, 4, 7]),
      (0, [0, 4, 7]), (4, [0, 3, 7]), (5, [0, 4, 7]), (0, [0, 4, 7]), (2, [0, 3, 7]), (7, [0, 4, 7]), (7, [0, 4, 7]), (0, [0, 4, 7])]

for b, (bar, (root, tri)) in enumerate(zip(MEL, CH)):
    tb = T0 + b * 3 * BEAT
    last = b == 15
    # 멜로디
    beat = 0
    for semi, ln in bar:
        put(tb + beat * BEAT + rng.uniform(0, 0.012), musicbox(f(semi), 3.4 if last else 2.6, 0.9), 0.30)
        beat += ln
    # 반주: 1박 근음(낮게), 2·3박 화음(작게) — 오르골 빗살처럼
    put(tb, musicbox(f(root - 24), 2.4, 0.8), 0.22)
    for k in (1, 2):
        for j, s_ in enumerate(tri[1:]):
            put(tb + k * BEAT + j * 0.018, musicbox(f(root + s_ - 12), 1.6, 0.6), 0.10)
    # 13마디부터 따뜻한 낮은 화음
    if b >= 12:
        g = 0.06 if b < 15 else 0.075
        d = 3 * BEAT + (3.0 if last else 0.25)
        put(tb, pad(f(root - 24), d), g)
        put(tb, pad(f(root + tri[1] - 24), d), g * 0.6)


# ---- 효과음: 타자(글자마다), 실행(작은 종), 흔들기(유리 방울 소리) ----
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
TYPE = [(2.6, 3.8, 27), (5.4, 6.4, 22), (8.0, 9.0, 21), (12.4, 14.0, 34), (17.4, 19.0, 34), (21.0, 22.2, 24), (24.4, 25.2, 13), (28.6, 30.2, 30), (10.25, 10.8, 3)]
EXEC = [0.0, 3.95, 6.55, 9.15, 10.95, 14.15, 19.15, 22.35, 25.35, 30.35]
SHAKE = 25.35
tick = np.zeros(int(0.012 * SR), np.float32)
for a, b, n in TYPE:
    for j in range(n):
        tk = a + (b - a) * j / n + rng.uniform(-0.006, 0.006)
        c = np.diff(rng.uniform(-1, 1, int(0.012 * SR)), prepend=0) * np.exp(-np.arange(int(0.012 * SR)) / SR / 0.003)
        put(tk, c, 0.05)
for e in EXEC:
    put(e + 0.02, musicbox(f(24), 1.2, 1.0), 0.07)
    put(e + 0.07, musicbox(f(31), 1.0, 0.8), 0.05)
for k in range(26):                                   # 흔들 때 유리 방울
    tk = SHAKE + rng.uniform(0, 1.4) ** 1.6
    put(tk, musicbox(f(rng.choice([24, 28, 31, 36, 40]), C5), 0.7, rng.uniform(0.4, 1)), 0.05)

# 아주 옅은 바람(눈 오는 밤)
wind = rng.normal(0, 1, N).astype(np.float32)
k = np.ones(400) / 400
wind = np.convolve(wind, k, mode="same")
wind *= 0.6 + 0.4 * np.sin(2 * np.pi * np.arange(N) / SR / 7.0)
out += wind / np.abs(wind).max() * 0.018

# 간단한 잔향(짧은 지연 세 개)
for dl, g in ((0.071, 0.25), (0.113, 0.18), (0.173, 0.12)):
    i = int(dl * SR)
    out[i:] += out[:-i] * g
out /= np.abs(out).max() / 0.85
fade = int(1.2 * SR)
out[-fade:] *= np.linspace(1, 0, fade) ** 1.5
out[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("music end of bar16:", round(T0 + 16 * 3 * BEAT, 2), "s")
