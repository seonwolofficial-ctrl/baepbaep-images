"""「christmas.py」 v3 소리: 오르골(새 멜로디) + 타자음 + 흔들 때 유리 방울. 샘플·기존 곡 없음. 줄 실행 '띵'은 없음.

나무 불이 켜지는 마디부터 멜로디가 한 옥타브 위로 겹치고 낮은 화음이 깔린다. 16마디 뒤에는 오르골이 느려지며 끝나는 꼬리.
사용: python3 -I globe3_music.py <출력.wav> <시간표.json>   (시간표는 globe3_reel.py timeline)
"""
import sys, json, wave
import numpy as np

TL = json.load(open(sys.argv[2]))
SR, DUR = 44100, float(TL["dur"])
N = int(SR * DUR)
out = np.zeros(N, np.float32)
rng = np.random.default_rng(9)
BEAT, T0, C5 = 60 / 84, 0.35, 523.25
KB = int(round((TL["events"]["treestar"] - T0) / (3 * BEAT)))      # 절정 마디

def f(semi, base=C5):
    return base * 2 ** (semi / 12)

def put(t, sig, g):
    i = int(t * SR)
    if i >= N or i < 0:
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
    return s * np.minimum(1, t / att) * np.minimum(1, (dur - t) / 0.8)

MEL = [[(4, 2), (7, 1)], [(12, 2), (11, 1)], [(9, 1), (7, 1), (4, 1)], [(7, 3)],
       [(5, 2), (9, 1)], [(14, 2), (12, 1)], [(11, 1), (9, 1), (5, 1)], [(7, 3)],
       [(4, 1), (5, 1), (7, 1)], [(12, 2), (16, 1)], [(14, 1), (12, 1), (9, 1)], [(7, 3)],
       [(5, 1), (4, 1), (2, 1)], [(7, 2), (-1, 1)], [(2, 1), (4, 1), (2, 1)], [(0, 3)]]
CH = [(0, [0, 4, 7]), (4, [0, 3, 7]), (9, [0, 3, 7]), (7, [0, 4, 7]), (5, [0, 4, 7]), (2, [0, 3, 7]), (5, [0, 4, 7]), (7, [0, 4, 7]),
      (0, [0, 4, 7]), (4, [0, 3, 7]), (5, [0, 4, 7]), (0, [0, 4, 7]), (2, [0, 3, 7]), (7, [0, 4, 7]), (7, [0, 4, 7]), (0, [0, 4, 7])]

for b, (bar, (root, tri)) in enumerate(zip(MEL, CH)):
    tb = T0 + b * 3 * BEAT
    last = b == 15
    hi = b >= KB
    beat = 0
    for semi, ln in bar:
        put(tb + beat * BEAT + rng.uniform(0, 0.012), musicbox(f(semi), 3.4 if last else 2.6, 0.9), 0.30)
        if hi:                                                   # 절정부터 한 옥타브 위가 겹침
            put(tb + beat * BEAT + 0.02, musicbox(f(semi + 12), 2.2, 0.8), 0.13)
        beat += ln
    put(tb, musicbox(f(root - 24), 2.4, 0.8), 0.22)
    for k in (1, 2):
        for j, s_ in enumerate(tri[1:]):
            put(tb + k * BEAT + j * 0.018, musicbox(f(root + s_ - 12), 1.6, 0.6), 0.10)
    if hi:
        d = 3 * BEAT + 0.3
        put(tb, pad(f(root - 24), d, 0.35 if b == KB else 0.6), 0.075)
        put(tb, pad(f(root + tri[1] - 24), d), 0.045)
        put(tb, pad(f(root + tri[2] - 24), d), 0.035)

# 꼬리: 오르골이 느려지며 으뜸화음을 한 음씩 (천천히 다가가는 마지막 장면)
tc = T0 + 16 * 3 * BEAT
put(tc - 0.2, pad(f(-24), DUR - tc + 0.2, 0.8), 0.07)
put(tc - 0.2, pad(f(-17), DUR - tc + 0.2, 0.8), 0.04)
gap = 0.46
for semi in (0, 7, 12, 16, 19, 24):
    if tc > DUR - 1.3:
        break
    put(tc, musicbox(f(semi), 3.2, 0.8), 0.24)
    tc += gap; gap *= 1.22

# 타자 소리: 글자마다 '딸깍' (사용자가 좋다고 한 그대로)
for tk in TL["clicks"]:
    tk += rng.uniform(-0.004, 0.004)
    c = np.diff(rng.uniform(-1, 1, int(0.012 * SR)), prepend=0) * np.exp(-np.arange(int(0.012 * SR)) / SR / 0.003)
    put(tk, c, 0.045)
# 흔들 때 유리 방울(세 번, 점점 크게)
for i in range(3):
    sh = TL["events"]["shake"] + 1.2 / 3 * i
    for k in range(10 + 6 * i):
        put(sh + rng.uniform(0, 1.0) ** 1.6, musicbox(f(rng.choice([24, 28, 31, 36, 40])), 0.7, rng.uniform(0.4, 1)), 0.04 + 0.01 * i)

# 옅은 바람
wind = np.convolve(rng.normal(0, 1, N).astype(np.float32), np.ones(400) / 400, mode="same")
wind *= 0.6 + 0.4 * np.sin(2 * np.pi * np.arange(N) / SR / 7.0)
out += wind / np.abs(wind).max() * 0.018
# 잔향
for dl, g in ((0.071, 0.25), (0.113, 0.18), (0.173, 0.12)):
    i = int(dl * SR)
    out[i:] += out[:-i] * g
out /= np.abs(out).max() / 0.85
fade = int(1.4 * SR)
out[-fade:] *= np.linspace(1, 0, fade) ** 1.5
out[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
print("climax bar", KB, "at", round(T0 + KB * 3 * BEAT, 2), "s; dur", DUR)
