"""Original score for the villain reel: a tiptoe detective-jazz tune, synthesized in code (no samples, no existing tune).
120 BPM = 15 frames a beat. Hook 1 bar | each villain 4 bars (scan bar + 3-bar theme on its own instrument) | self 4 bars | end 2 bars.
Steady low level, no ducking. Stereo."""
import wave
import numpy as np
from scipy.signal import lfilter, butter, sosfilt
import rpg_sfx as X

SR, BEAT = 44100, 0.5
hz = lambda n: 440 * 2 ** ((n - 69) / 12)
rng = np.random.default_rng(3)


def T(d):
    return np.arange(int(SR * d)) / SR


def fade(w, a=.004, r=.03):
    a, r = int(SR * a), min(int(SR * r), len(w) // 2)
    w[:a] *= np.linspace(0, 1, a); w[-r:] *= np.linspace(1, 0, r)
    return w


def bass(n, d):                                        # plucked upright bass (string model)
    N = SR / hz(n) - .5
    k = int(N); L = int(SR * (d + .12)); x = np.zeros(L)
    x[:k] = sosfilt(butter(2, 1400, fs=SR, output='sos'), rng.uniform(-1, 1, k))
    a = np.zeros(k + 2); a[0] = 1; f = N - k
    a[k] = -.996 * (1 - f) ; a[k + 1] = -.996 * f
    w = lfilter([1], a, x); w = sosfilt(butter(1, 1800, fs=SR, output='sos'), w)
    t = T(d + .12)[:L]
    w = w / np.abs(w).max() * np.exp(-2.2 * t) + .35 * np.sin(2 * np.pi * hz(n) * t) * np.exp(-3 * t)
    return fade(w, .003, .08) * .8


def vibes(n, d):
    t = T(d + .9); f = hz(n)
    return fade((np.sin(2*np.pi*f*t) * np.exp(-2.6*t) + .22*np.sin(2*np.pi*4*f*t) * np.exp(-9*t)) * (1 + .25*np.sin(2*np.pi*5.2*t))) * .5


def xylo(n, d):
    t = T(.28); f = hz(n)
    return fade(np.sin(2*np.pi*f*t) * np.exp(-17*t) + .35*np.sin(2*np.pi*3*f*t) * np.exp(-34*t), .0015) * .75


def box(n, d):                                         # music box
    t = T(d + 1.2); f = hz(n)
    return fade(np.sin(2*np.pi*f*t) * np.exp(-3.2*t) + .16*np.sin(2*np.pi*5.4*f*t) * np.exp(-12*t), .002) * .6


def flute(n, d):
    t = T(d); f = hz(n) * (1 + .005*np.sin(2*np.pi*5.5*t) * np.clip(t/.25, 0, 1))
    p = 2*np.pi*np.cumsum(f) / SR
    return fade(np.sin(p) + .22*np.sin(2*p) + .06*np.sin(3*p), .035, .07) * .5


def reed(n, d, amps=(1, .05, .5, .04, .28, .02, .12), a=.018, bend=0):   # clarinet; brassier with other amps
    t = T(d); f = hz(n + bend * np.exp(-t * 14)); p = 2*np.pi*np.cumsum(f) / SR
    return fade(sum(k * np.sin((i + 1) * p) for i, k in enumerate(amps)), a, .05) * .33


def tuba(n, d):
    return reed(n, d, (1, .75, .5, .32, .2, .1), .03, -1.2)


def harpsi(n, d):
    t = T(d + .35); f = hz(n)
    return fade(sum(np.sin(2*np.pi*f*i*t) * np.exp(-(3.5 + i)*t) / i**.8 for i in range(1, 9)), .0015, .06) * .3


def slide(n0, n1, d):                                  # lazy whistle
    t = T(d); f = hz(n0 + (n1 - n0) * (t/d)**1.5) * (1 + .008*np.sin(2*np.pi*6*t)); p = 2*np.pi*np.cumsum(f)/SR
    return fade(np.sin(p), .05, .12) * .4


def snap():                                            # finger snap: one short, soft, band-limited click
    t = T(.09); w = sosfilt(butter(2, [1300, 2600], 'band', fs=SR, output='sos'), rng.normal(size=len(t))) * np.exp(-70*t)
    return fade(w / np.abs(w).max(), .001) * .3


class Score:
    def __init__(s, total):
        s.b = np.zeros((int(SR * total) + 3 * SR, 2))

    def at(s, beat, w, vol=1., pan=0.):
        i = int(beat * BEAT * SR); g = np.array([np.cos((pan + 1)*np.pi/4), np.sin((pan + 1)*np.pi/4)]) * vol
        s.b[i:i + len(w)] += w[:len(s.b) - i, None] * g

    def line(s, inst, b0, notes, vol=1., pan=0., tr=0):   # notes: (beat, midi, beats long)
        for b, n, d in notes:
            s.at(b0 + b, inst(n + tr, d * BEAT), vol, pan)


SW = 2 / 3                                             # swung off-beat
WALK = [50, 53, 57, 53, 55, 50, 46, 50, 45, 49, 52, 49]
CH = [(65, 69, 72), (65, 70, 74), (61, 67, 70)]        # Dm7 | Gm7 | A7b9 (upper notes)


def comp(s, b0, tr, vol=.3):
    for bar, c in enumerate(CH):
        for off in (1 + SW, 3 + SW):
            for n in c:
                s.at(b0 + bar*4 + off, vibes(n + tr, .3), vol, .25)


def theme(s, k, b, tr):
    if k != 2:
        s.line(bass, b, [(i, n, .9) for i, n in enumerate(WALK)], .9, 0, tr)
    if k == 0:                                         # woodpecker: xylophone pecking
        pk = lambda t0, n, m: [(t0 + i*.25, n, .2) for i in range(m)]
        s.line(xylo, b, pk(0, 81, 4) + [(1, 86, .4)] + pk(2, 81, 4) + [(3, 89, .4)] + pk(4, 82, 4) + [(5, 86, .4)] + pk(6, 82, 4) + [(7, 79, .4)]
               + pk(8, 81, 10) + [(11, 85, .4)], .75, -.25, tr); comp(s, b, tr, .2)
    elif k == 1:                                       # cuckoo: flute calling two falling notes
        s.line(flute, b, [(0, 77, .55), (SW, 74, 1.1), (2, 77, .55), (2+SW, 74, 1.1), (4, 82, .55), (4+SW, 79, 1.1), (6, 82, .55), (6+SW, 79, 1.1),
                          (8, 81, .9), (9, 79, .6), (9+SW, 77, .3), (10, 76, 1.6)], .75, -.2, tr); comp(s, b, tr)
    elif k == 2:                                       # penguin: tuba waddle, then a yawn of a whistle
        s.line(tuba, b, [(0, 50, .55), (1, 57, .4), (2, 50, .55), (3, 57, .4), (4, 55, .55), (5, 58, .4), (6, 55, .55), (7, 58, .4),
                         (8, 57, .5), (9, 55, .5), (10, 45, 1.5)], .8, 0, tr)
        s.at(b + 2.5, slide(74 + tr, 81 + tr, .55), .55, .4); s.at(b + 6.5, slide(82 + tr, 74 + tr, .65), .55, .4); s.at(b + 10, slide(81 + tr, 69 + tr, .95), .6, .4)
    elif k == 3:                                       # magpie: a phrase passed left/right, changed every time it is retold
        ph = [(74, 77, 76, 74), (74, 77, 76, 79), (74, 77, 80, 79), (75, 82, 80, 81)]
        for i, p in enumerate(ph):
            s.line(reed if i % 2 == 0 else vibes, b + i*2, [(t, n, .3) for t, n in zip((0, SW, 1, 1+SW), p)], .7 if i % 2 == 0 else 1., -.55 if i % 2 == 0 else .55, tr)
        for i, n in enumerate((69, 73, 76, 79, 82, 81, 79, 76)):
            s.at(b + 8 + i/3, (reed if i % 2 == 0 else vibes)(n + tr, .16), .65, -.5 if i % 2 == 0 else .5)
        s.at(b + 11, vibes(85 + tr, .4), .9)
    else:                                              # goose: haughty harpsichord, ending on a honk
        s.line(harpsi, b, [(0, 86, .7), (.75, 85, .2), (1, 86, .9), (2, 81, .9), (3, 77, .9), (4, 82, .7), (4.75, 81, .2), (5, 82, .9), (6, 79, .9), (7, 74, .9),
                           (8, 81, .9), (9, 85, .7)] + [(9.75 + i*.125, 88 if i % 2 else 86, .12) for i in range(8)], .85, -.15, tr)
        for bar, c in enumerate(CH):
            for n in c:
                s.at(b + bar*4, harpsi(n + tr, .5), .4, .2)
        s.at(b + 11, reed(57 + tr, .42, (.7, 1, .9, .8, .6, .45, .3, .2), .012, -2), .75, .1)


def compose(total):
    s = Score(total)
    s.line(bass, 0, [(0, 50, .9), (1, 57, .9), (2, 56, .9), (3, 53, .9)], .9)                       # hook
    for n in CH[0]:
        s.at(2 + SW, vibes(n, .3), .4)
    s.at(1, snap()); s.at(3, snap())
    for k in range(5):                                                                              # five villains, a semitone higher each time
        b, tr = 4 + 16*k, k
        s.line(bass, b, [(0, 50, .8), (1, 57, .8), (3, 56, .5), (3+SW, 57, .3)], .9, 0, tr)
        for n in (62, 65, 68, 71):                                                                  # target locked: one suspicious chord
            s.at(b + 2, vibes(n + tr, .5), .5, .2)
        for i in range(8):
            s.at(b + 2*i + 1, snap(), .9, .3)
        theme(s, k, b + 4, tr)
    b = 84                                                                                          # "...me?": the band stops, a small music box is left
    s.line(bass, b, [(0, 45, .8), (1, 52, .8), (2, 51, .8)], .9)
    s.line(box, b, [(5, 76, .8), (6, 76, .8), (7, 81, 1.5), (9, 79, .8), (10, 76, .8), (11, 72, 1.6), (13, 74, .8), (14, 71, .8), (15, 69, .9)], .85)
    for t, c in ((5, (57, 64)), (7, (53, 60)), (9, (48, 55)), (11, (53, 57)), (13, (52, 59)), (15, (57, 60))):
        for n in c:
            s.at(b + t, vibes(n, .8), .4)
    b = 100                                                                                         # ending: everyone back, warm C major
    for t, c in ((0, (60, 64, 67, 71)), (2, (57, 60, 65, 69)), (3, (59, 62, 65, 67)), (4, (60, 64, 67, 72, 74))):
        for n in c:
            s.at(b + t, vibes(n, 1.2), .55, .15)
    s.line(bass, b, [(0, 48, 1), (1, 52, .9), (2, 53, .9), (3, 55, .9), (4, 48, 2.5)], .9)
    s.line(flute, b, [(0, 76, .9), (1, 79, .9), (2, 81, .9), (3, 83, .9), (4, 84, 2.8)], .55, -.2)
    m = s.b
    for d, g in ((.031, .2), (.047, .16), (.071, .12), (.113, .08)):                                 # small room
        i = int(d * SR); m[i:] += g * m[:-i, ::-1]
    m = m[:int(SR * total)]
    f = int(SR * .5); m[-f:] *= np.linspace(1, 0, f)[:, None]
    return m


def render(events, total, path):
    """Same effects and effect level as before, over the new score."""
    e = np.zeros(int(SR * total) + SR)
    for t, ev in events:
        w = X.tick(ev[1]) if isinstance(ev, tuple) else X.SOUNDS[ev]()
        i = int(t * SR); e[i:i + len(w)] += w[:len(e) - i]
    e = e[:int(SR * total)]; e *= .85 * .8 / np.abs(e).max()
    m = compose(total); old = X.bgm(4); old *= .13 / np.abs(old).max()
    rms = lambda x: np.sqrt((x**2).mean())
    m *= rms(old) * 1.6 / rms(m.mean(1))                 # +4 dB over the old BGM: softer timbre, needs a little more to be heard
    m = np.tanh(m / .35) * .35
    out = np.clip(e[:, None] * .85 + m, -.97, .97)
    print('music rms dB %.1f  peak %.2f | mix peak %.2f' % (20*np.log10(rms(m)), np.abs(m).max(), np.abs(out).max()))
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
