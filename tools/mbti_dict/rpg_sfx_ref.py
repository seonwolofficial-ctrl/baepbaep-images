"""8-bit sound effects synthesized from square/noise waves (no samples, no third-party audio)."""
import wave
import numpy as np

SR = 44100


def sq(freq, dur, vol=0.18, duty=0.5, f_end=None, decay=True):
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = np.full(n, float(freq)) if f_end is None else np.linspace(freq, f_end, n)
    phase = np.cumsum(f) / SR
    w = np.where((phase % 1.0) < duty, 1.0, -1.0)
    env = np.linspace(1, 0.15, n) if decay else np.ones(n)
    a = min(n, int(SR * 0.004))  # tiny attack/release to avoid clicks
    env[:a] *= np.linspace(0, 1, a); env[-a:] *= np.linspace(1, 0, a)
    return w * env * vol


def noise(dur, vol=0.2, seed=7):
    n = int(SR * dur)
    w = np.random.default_rng(seed).choice([-1.0, 1.0], n)
    w = np.repeat(w[::8], 8)[:n]  # chunky 8-bit noise
    return w * np.linspace(1, 0, n) ** 2 * vol


def punch():
    s = noise(0.08, 0.22)
    b = sq(95, 0.12, 0.22, 0.5, f_end=55)
    out = np.zeros(max(len(s), len(b))); out[:len(s)] += s; out[:len(b)] += b
    return out


def seq(notes, step, vol=0.18, duty=0.5):
    return np.concatenate([sq(f, step, vol, duty) for f in notes])


SOUNDS = {
    'start': lambda: seq([523, 659, 784, 1047], 0.08, 0.16),
    'cursor': lambda: sq(880, 0.045, 0.13, 0.25),
    'select': lambda: np.concatenate([sq(988, 0.06, 0.15), sq(1319, 0.11, 0.15)]),
    'pop': lambda: sq(420, 0.09, 0.15, 0.5, f_end=980),
    'up': lambda: None,       # pitch given per tick (see tick)
    'buzz': lambda: sq(140, 0.28, 0.17, 0.5, f_end=90, decay=False) * np.linspace(1, 0.3, int(SR * 0.28)),
    'type': lambda: sq(1600, 0.018, 0.07, 0.125),
    'blink': lambda: sq(1047, 0.05, 0.10, 0.25),
    'bbak': lambda: np.concatenate([punch(), np.zeros(int(SR * 0.02)), punch()]),      # 0: instant double hit
    'alarm': lambda: np.concatenate([seq([1319, 988] * 3, 0.09, 0.16, 0.25),             # 99 in the worst slot: siren
                                     seq([784, 740, 698], 0.12, 0.16), sq(659, 0.42, 0.16, 0.5, f_end=600)]),  # + 띠로리~
    'end': lambda: seq([784, 1047, 1319, 1568, 2093], 0.09, 0.15),
}


def tick(freq, vol=0.09):
    return sq(freq, 0.03, vol, 0.25)


def render(events, total, path, music=False):
    """events: list of (seconds, name) or (seconds, ('tick', freq)). music=True adds the ducked BGM."""
    buf = np.zeros(int(SR * total) + SR)
    for t, ev in events:
        s = tick(ev[1]) if isinstance(ev, tuple) else SOUNDS[ev]()
        i = int(t * SR)
        buf[i:i + len(s)] += s[:len(buf) - i]
    buf = buf[:int(SR * total)]
    peak = np.abs(buf).max() or 1
    buf *= 0.85 / peak  # effects near full scale
    if music:
        m = bgm(total)
        m *= 0.13 / (np.abs(m).max() or 1)   # steady, low level the whole time (no ducking: user preference)
        buf = buf * 0.8 + m
        buf = np.clip(buf, -0.95, 0.95)
    pcm = (buf * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# ---------------- original 8-bit BGM (composed for this reel, not based on any existing tune) ----------------
BPM = 132
EIGHTH = 60 / BPM / 2
# lead melody, 8 bars of eighth notes (MIDI numbers, None = rest). Chords: C | Am | F | G | C | Am | F | G
LEAD = [76, 79, 84, 79, 76, 79, 81, 79,
        76, None, 72, 76, 81, None, 79, 76,
        77, 81, 84, 81, 79, 77, 76, 74,
        74, None, 67, 71, 74, 77, 76, 74,
        72, 76, 79, 84, 83, 79, 76, 79,
        81, None, 81, 79, 76, None, 72, None,
        77, None, 81, None, 79, 77, 74, None,
        79, 77, 76, 74, 71, None, 74, None]
ROOTS = [48, 45, 41, 43, 48, 45, 41, 43]  # C3 A2 F2 G2 ...


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def tri(freq, dur, vol):
    n = int(SR * dur)
    ph = (np.arange(n) * freq / SR) % 1.0
    w = 4 * np.abs(ph - 0.5) - 1
    env = np.ones(n); a = min(n, int(SR * 0.005)); env[-a:] = np.linspace(1, 0, a)
    return w * env * vol


def bgm_loop():
    bar = EIGHTH * 8
    buf = np.zeros(int(SR * bar * 8) + SR)
    for i, n in enumerate(LEAD):
        if n is None:
            continue
        s = sq(midi(n), EIGHTH * 0.9, 0.10, 0.25)
        j = int(i * EIGHTH * SR); buf[j:j + len(s)] += s
    for b, r in enumerate(ROOTS):          # bass: root, fifth, root, fifth (quarter notes)
        for q, n in enumerate([r, r + 7, r, r + 7]):
            s = tri(midi(n), EIGHTH * 1.8, 0.16)
            j = int((b * 8 + q * 2) * EIGHTH * SR); buf[j:j + len(s)] += s
    for i in range(64):                    # soft hi-hat on off-beats
        if i % 2 == 1:
            s = noise(0.03, 0.035, seed=i)
            j = int(i * EIGHTH * SR); buf[j:j + len(s)] += s
    return buf[:int(SR * bar * 8)]


def bgm(total):
    loop = bgm_loop()
    n = int(SR * total)
    out = np.tile(loop, n // len(loop) + 1)[:n]
    f = int(SR * 1.0); out[-f:] *= np.linspace(1, 0, f)   # fade out at the end
    return out


def duck_env(sfx, floor=0.3):
    """1.0 when no effect is playing, `floor` while one plays (5 ms attack, 150 ms release)."""
    act = (np.abs(sfx) > 0.005).astype(float)
    win = int(SR * 0.02)
    act = np.convolve(act, np.ones(win), 'same') > 0
    target = np.where(act, floor, 1.0)
    env = np.empty_like(target); cur = 1.0
    a, r = 1 - np.exp(-1 / (SR * 0.005)), 1 - np.exp(-1 / (SR * 0.15))
    for i, t in enumerate(target):        # simple one-pole follower
        cur += (t - cur) * (a if t < cur else r)
        env[i] = cur
    return env
