"""Sound for the santa cart reel. Original 8-bit melody (written for this reel, not based on any carol),
effects synthesized from square/triangle/noise waves (rpg_sfx helpers). No samples."""
import wave
import numpy as np
from rpg_sfx import SR, sq, noise, seq, tri, midi, SOUNDS as RPG


def bell():
    """sleigh-bell-like shimmer: bright detuned squares with fast decay, 3 shakes"""
    out = np.zeros(int(SR * 0.5))
    for k, t0 in enumerate((0.0, 0.11, 0.2)):
        s = sq(2637, 0.14, 0.07, 0.25) + sq(3136, 0.14, 0.05, 0.125)
        j = int(t0 * SR); out[j:j + len(s)] += s
    return out


def step():                         # tiny "끙" footstep
    return sq(180, 0.05, 0.08, 0.5, f_end=140)


def creak():                        # wheel turns one notch
    return np.concatenate([sq(300, 0.12, 0.12, 0.125, f_end=420), sq(420, 0.1, 0.10, 0.125, f_end=260)])


def flop():                         # 부웅 + soft thud
    return np.concatenate([sq(220, 0.35, 0.15, 0.5, f_end=90, decay=False) * np.linspace(1, 0.2, int(SR * 0.35)),
                           noise(0.08, 0.12)])


ORGEL = [79, 76, 72, 76, 74, 71, 67, None, 72, 74, 76, 79, 77, 74, 72, None]   # 2 bars, eighths at 96 BPM


def orgel():
    e = 60 / 96 / 2
    out = np.zeros(int(SR * (e * len(ORGEL) + 1.2)))
    for i, n in enumerate(ORGEL):
        if n is None:
            continue
        dur = e * (2.5 if i in (6, 14) else 1.4)
        s = tri(midi(n + 12), dur, 0.16) * np.linspace(1, 0, int(SR * dur)) ** 1.5
        j = int(i * e * SR); out[j:j + len(s)] += s
    return out


SOUNDS = dict(RPG)
SOUNDS.update({'bell': bell, 'step': step, 'creak': creak, 'flop': flop, 'orgel': orgel})

# --- original BGM: 120 BPM, G major, I-vi-IV-V twice with a turnaround ---
BPM = 120
E = 60 / BPM / 2
LEAD = [67, 71, 74, 71, 72, 71, 69, 67,
        64, 67, 71, 67, 69, None, 67, None,
        72, 76, 74, 72, 71, 72, 74, None,
        74, 72, 71, 69, 71, 69, 67, None,
        67, 71, 74, 79, 78, 76, 74, 71,
        72, None, 76, 74, 72, 71, 69, None,
        72, 71, 69, 72, 71, 69, 67, 69,
        71, None, 69, None, 67, None, None, None]
ROOTS = [43, 40, 36, 38, 43, 40, 36, 38]


def bgm(total):
    bar = E * 8
    loop = np.zeros(int(SR * bar * 8) + SR)
    for i, n in enumerate(LEAD):
        if n is None:
            continue
        s = sq(midi(n), E * 0.85, 0.10, 0.25)
        j = int(i * E * SR); loop[j:j + len(s)] += s
    for b, r in enumerate(ROOTS):
        for q, n in enumerate([r, r + 7, r + 12, r + 7]):
            s = tri(midi(n), E * 1.8, 0.15)
            j = int((b * 8 + q * 2) * E * SR); loop[j:j + len(s)] += s
    for i in range(64):
        if i % 2 == 1:
            s = noise(0.03, 0.03, seed=i)
            j = int(i * E * SR); loop[j:j + len(s)] += s
    loop = loop[:int(SR * bar * 8)]
    n = int(SR * total)
    out = np.tile(loop, n // len(loop) + 1)[:n]
    f = int(SR * 0.6); out[-f:] *= np.linspace(1, 0, f)
    return out


def render(events, total, path):
    buf = np.zeros(int(SR * total) + SR * 3)
    music_end = None
    for t, ev in events:
        if ev == 'flop':
            music_end = t
        s = SOUNDS[ev]()
        i = int(t * SR)
        buf[i:i + len(s)] += s
    buf = buf[:int(SR * total)]
    buf *= 0.85 / (np.abs(buf).max() or 1)
    m = bgm(music_end or total)
    m *= 0.13 / (np.abs(m).max() or 1)        # steady low level, no ducking (2026-12-10 decision)
    buf[:len(m)] += m
    buf = np.clip(buf, -0.95, 0.95)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())
