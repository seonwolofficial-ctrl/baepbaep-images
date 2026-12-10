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
    'end': lambda: seq([784, 1047, 1319, 1568, 2093], 0.09, 0.15),
}


def tick(freq, vol=0.09):
    return sq(freq, 0.03, vol, 0.25)


def render(events, total, path):
    """events: list of (seconds, name) or (seconds, ('tick', freq))."""
    buf = np.zeros(int(SR * total) + SR)
    for t, ev in events:
        s = tick(ev[1]) if isinstance(ev, tuple) else SOUNDS[ev]()
        i = int(t * SR)
        buf[i:i + len(s)] += s[:len(buf) - i]
    buf = buf[:int(SR * total)]
    peak = np.abs(buf).max() or 1
    buf *= 0.85 / peak  # normalize so the effects are clearly audible under music added in the app
    pcm = (buf * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
