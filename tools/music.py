"""Synthesize an original ambient score for the OPEN promo videos.

Pad + sparse bells + soft sub, with a synthetic reverb. No samples, no third-party material.
"""
import sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
rng = np.random.default_rng(7)


def hz(name):
    notes = {'C': -9, 'C#': -8, 'D': -7, 'E': -5, 'F': -4, 'F#': -3, 'G': -2, 'G#': -1, 'A': 0, 'Bb': 1, 'B': 2}
    n, o = name[:-1], int(name[-1])
    return 440.0 * 2 ** ((notes[n] + 12 * (o - 4)) / 12)


def env_ar(n, a, r):
    e = np.ones(n)
    a = min(int(a * SR), n // 2); r = min(int(r * SR), n // 2)
    e[:a] = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, a))
    e[n - r:] = 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, r))
    return e


def pad_voice(freq, dur, lfo_phase):
    n = int(dur * SR); t = np.arange(n) / SR
    L = np.zeros(n); R = np.zeros(n)
    for det, pan in ((-6, 0.2), (0, 0.5), (6, 0.8)):
        f = freq * 2 ** (det / 1200)
        v = np.zeros(n)
        for h in range(1, 7):
            v += np.sin(2 * np.pi * f * h * t + h) / h ** 1.35
        L += v * (1 - pan); R += v * pan
    trem = 1 + 0.12 * np.sin(2 * np.pi * 0.13 * t + lfo_phase)
    return L * trem, R * trem


def lowpass(x, fc):
    b, a = signal.butter(2, fc / (SR / 2))
    return signal.lfilter(b, a, x)


def bell(freq, dur=6.0, vel=1.0, pan=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    parts = ((1.0, 1.0, 3.8), (2.0, 0.32, 2.4), (2.76, 0.2, 1.6), (4.2, 0.1, 1.0), (5.4, 0.05, 0.6))
    y = np.zeros(n)
    for ratio, amp, dec in parts:
        y += amp * np.sin(2 * np.pi * freq * ratio * t) * np.exp(-t / dec)
    y *= np.minimum(1, t / 0.006)
    y *= vel
    return y * (1 - pan) * 1.4, y * pan * 1.4


def reverb_ir(sec=3.6):
    n = int(sec * SR); t = np.arange(n) / SR
    out = []
    for _ in range(2):
        ir = rng.standard_normal(n) * np.exp(-t / 0.9)
        ir = lowpass(ir, 4200)
        ir[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
        out.append(ir / np.sqrt(np.sum(ir ** 2)))
    return out


def render(total, chords, bells, out, fade_out=3.0, pad_gain=0.5, bell_gain=0.42, fade_in=1.5, bell_fn=None, extra=None):
    bell_fn = bell_fn or bell
    n = int(total * SR)
    padL = np.zeros(n); padR = np.zeros(n)
    xf = 2.2
    for ci, (start, end, notes) in enumerate(chords):
        s = max(0.0, start - (xf / 2 if ci else 0)); e = min(total, end + xf / 2)
        dur = e - s
        i0 = int(s * SR)
        atk = 3.0 if ci == 0 else xf; rel = xf if end < total else 3.0
        for k, nm in enumerate(notes):
            l, r = pad_voice(hz(nm), dur, k * 1.3 + ci)
            env = env_ar(len(l), atk, rel)
            gain = 0.55 if hz(nm) < 100 else 1.0
            padL[i0:i0 + len(l)] += l[: n - i0] * env[: n - i0] * gain if i0 + len(l) > n else l * env * gain
            padR[i0:i0 + len(r)] += r[: n - i0] * env[: n - i0] * gain if i0 + len(r) > n else r * env * gain
    padL = lowpass(padL, 1700); padR = lowpass(padR, 1700)
    bl = np.zeros(n); br = np.zeros(n)
    for (t0, nm, vel, pan) in bells:
        l, r = bell_fn(hz(nm), vel=vel, pan=pan)
        i0 = int(t0 * SR); m = min(len(l), n - i0)
        if m > 0:
            bl[i0:i0 + m] += l[:m]; br[i0:i0 + m] += r[:m]
    dry = np.stack([padL * pad_gain / 6 + bl * bell_gain, padR * pad_gain / 6 + br * bell_gain])
    if extra is not None:
        dry = dry + extra[:, :n]
    irl, irr = reverb_ir()
    wetL = signal.fftconvolve(dry[0], irl)[:n]; wetR = signal.fftconvolve(dry[1], irr)[:n]
    mix = np.stack([dry[0] * 0.72 + wetL * 0.55, dry[1] * 0.72 + wetR * 0.55])
    b, a = signal.butter(2, 32 / (SR / 2), 'high')
    mix = signal.lfilter(b, a, mix, axis=1)
    mix = np.tanh(mix * 1.1)
    g = np.ones(n)
    fi = int(fade_in * SR); fo = int(fade_out * SR)
    g[:fi] = np.linspace(0, 1, fi) ** 2; g[n - fo:] = np.linspace(1, 0, fo) ** 1.5
    mix *= g
    mix *= 0.89 / np.max(np.abs(mix))
    wavfile.write(out, SR, (mix.T * 32767).astype(np.int16))
    print('wrote', out, f'{total}s')



def pluck(freq, dur=1.6, vel=1.0, pan=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.zeros(n)
    for h in range(1, 8):
        y += np.sin(2 * np.pi * freq * h * t) / h * np.exp(-t * (2.6 + 1.9 * h))
    y *= np.minimum(1, t / 0.004) * vel * 1.1
    return y * (1 - pan) * 1.4, y * pan * 1.4


def rhodes(freq, dur=3.5, vel=1.0, pan=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    idx = 1.5 * np.exp(-t / 0.55) + 0.18
    y = np.sin(2 * np.pi * freq * t + idx * np.sin(2 * np.pi * freq * t)) * np.exp(-t / 2.3)
    y += 0.07 * np.sin(2 * np.pi * freq * 14 * t) * np.exp(-t / 0.05)
    y *= (1 + 0.06 * np.sin(2 * np.pi * 4.6 * t)) * np.minimum(1, t / 0.005) * vel
    return y * (1 - pan) * 1.3, y * pan * 1.3


def thump(dur=0.6, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 46 + 60 * np.exp(-t / 0.05)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.22) * vel
    return y, y


def tick(vel=1.0):
    n = int(0.09 * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    b, a = signal.butter(2, 6500 / (SR / 2), 'high')
    y = signal.lfilter(b, a, x) * np.exp(-t / 0.018) * vel
    return y, y * 0.8


def sub_note(freq, dur, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * freq * t) * env_ar(n, 0.02, min(0.6, dur / 2)) * vel
    return y, y


def put(buf, sig, t0, gain=1.0):
    i0 = int(t0 * SR)
    if i0 >= buf.shape[1]: return
    l, r = sig; m = min(len(l), buf.shape[1] - i0)
    buf[0, i0:i0 + m] += l[:m] * gain; buf[1, i0:i0 + m] += r[:m] * gain


def upper(notes):
    return [x for x in notes if int(x[-1]) >= 3]


def arrange_pulse(total, chords, short):
    buf = np.zeros((2, int(total * SR)))
    beat = 60 / 84
    for ci, (s0, e0, notes) in enumerate(chords):
        arp = [hz(x) * 2 for x in upper(notes)]
        pat = [0, 2, 1, 3, 2, 1, 3, 2]
        k = 0; t = s0 + (0.4 if (short and ci == 0) else 0)
        active_from = 0.0 if short else 7.0
        while t < e0 - 0.2:
            if t >= active_from:
                prog = min(1.0, t / total)
                vel = (0.35 + 0.65 * prog) if not short else 0.35 + 0.4 * (t / total)
                f = arp[pat[k % 8] % len(arp)]
                put(buf, pluck(f, vel=vel, pan=0.3 + 0.4 * ((k % 4) / 3)), t, 0.5)
            k += 1; t += beat / 2
        if not short and 26 <= s0 < 67:
            tb = s0
            while tb < e0 - 0.1:
                put(buf, thump(vel=0.5), tb, 0.55)
                if s0 >= 55:
                    for j in range(2):
                        put(buf, tick(0.35), tb + beat * (0.5 + j) / 2 * 2 / 2 if False else tb + beat * 0.5, 0.25)
                tb += beat
    if short:
        put(buf, thump(vel=0.7), 4.2, 0.7); put(buf, tick(0.4), 6.0, 0.3)
    else:
        put(buf, thump(vel=0.8), 67.0, 0.6)
    return buf


def arrange_keys(total, chords, short):
    buf = np.zeros((2, int(total * SR)))
    beat = 60 / 66; bar = 4 * beat
    for ci, (s0, e0, notes) in enumerate(chords):
        ups = [hz(x) for x in upper(notes)]
        root = hz(notes[0])
        t = s0 + (0.3 if (short and ci == 0) else 0)
        while t < e0 - 0.4:
            put(buf, sub_note(root, bar * 0.9, 0.8), t, 0.6)
            for j, f in enumerate(ups):
                put(buf, rhodes(f, vel=0.55, pan=0.35 + 0.1 * j), t + 0.03 * j, 0.55)
            t2 = t + beat * 2.5
            if t2 < e0 - 0.3:
                for j, f in enumerate(ups[1:]):
                    put(buf, rhodes(f, dur=2.2, vel=0.38, pan=0.4 + 0.1 * j), t2 + 0.03 * j, 0.5)
            t += bar
        if not short and 26 <= s0 < 67:
            te = s0
            while te < e0 - 0.1:
                put(buf, tick(0.3), te, 0.22)
                te += beat / 2
    return buf


which = sys.argv[1]
OUT = sys.argv[2]
style = sys.argv[3] if len(sys.argv) > 3 else 'a'

if which == 'youtube':
    chords = [
        (0, 7, ['D2', 'D3', 'A3', 'E4']),
        (7, 15, ['D2', 'D3', 'F#3', 'A3', 'E4']),
        (15, 26, ['B1', 'B2', 'D3', 'F#3', 'C#4']),
        (26, 38, ['G2', 'D3', 'B3', 'F#4']),
        (38, 45, ['D2', 'D3', 'F#3', 'A3', 'E4']),
        (45, 55, ['B1', 'B2', 'D3', 'F#3', 'C#4']),
        (55, 61, ['G2', 'D3', 'B3', 'F#4']),
        (61, 67, ['A2', 'E3', 'A3', 'D4', 'E4']),
        (67, 75, ['D2', 'D3', 'F#3', 'A3', 'D4']),
    ]
    bells = [
        (2.4, 'D5', 0.8, 0.5),
        (7.4, 'A4', 0.6, 0.4), (9.4, 'F#5', 0.5, 0.6),
        (15.5, 'D5', 0.6, 0.35), (18.0, 'F#5', 0.6, 0.5), (20.5, 'A5', 0.6, 0.65),
        (26.4, 'D5', 0.55, 0.3), (28.2, 'F#5', 0.55, 0.45), (30.0, 'A5', 0.55, 0.55),
        (31.8, 'B4', 0.55, 0.65), (33.6, 'D6', 0.55, 0.5),
        (38.4, 'A4', 0.6, 0.5), (40.2, 'F#5', 0.5, 0.4),
        (45.4, 'F#4', 0.55, 0.45), (48.0, 'B4', 0.45, 0.55), (50.0, 'D5', 0.45, 0.4),
        (56.6, 'F#5', 0.55, 0.35), (58.4, 'A5', 0.55, 0.5), (60.2, 'B5', 0.55, 0.65), (62.0, 'D6', 0.6, 0.5),
        (68.2, 'D5', 0.85, 0.5), (69.2, 'A5', 0.55, 0.4), (71.0, 'F#5', 0.45, 0.6),
    ]
    total, fo, fi, short = 75, 4.0, 1.5, False
else:
    chords = [(0, 4.1, ['D2', 'D3', 'A3', 'E4']), (4.1, 9, ['D2', 'D3', 'F#3', 'A3', 'D4'])]
    bells = [(2.6, 'D5', 0.75, 0.5), (4.2, 'A5', 0.85, 0.5), (6.0, 'F#5', 0.45, 0.6)]
    total, fo, fi, short = 9, 2.0, 0.8, True

if style == 'a':
    render(total, chords, bells, OUT, fade_out=fo, fade_in=fi)
elif style == 'b':
    render(total, chords, bells, OUT, fade_out=fo, fade_in=fi, pad_gain=0.3, bell_gain=0.45, bell_fn=pluck,
           extra=arrange_pulse(total, chords, short))
elif style == 'c':
    render(total, chords, bells, OUT, fade_out=fo, fade_in=fi, pad_gain=0.18, bell_gain=0.4, bell_fn=rhodes,
           extra=arrange_keys(total, chords, short))
