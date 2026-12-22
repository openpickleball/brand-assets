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


def reverb_ir(sec=3.6, lp=4200):
    n = int(sec * SR); t = np.arange(n) / SR
    out = []
    for _ in range(2):
        ir = rng.standard_normal(n) * np.exp(-t / 0.9)
        ir = lowpass(ir, lp)
        ir[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
        out.append(ir / np.sqrt(np.sum(ir ** 2)))
    return out


def render(total, chords, bells, out, fade_out=3.0, pad_gain=0.5, bell_gain=0.42, fade_in=1.5, bell_fn=None, extra=None, dry_extra=None, rev=0.55, ir_lp=4200, master_lp=None):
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
    irl, irr = reverb_ir(lp=ir_lp)
    wetL = signal.fftconvolve(dry[0], irl)[:n]; wetR = signal.fftconvolve(dry[1], irr)[:n]
    mix = np.stack([dry[0] * 0.72 + wetL * rev, dry[1] * 0.72 + wetR * rev])
    if dry_extra is not None:
        mix = mix + dry_extra[:, :n]
    b, a = signal.butter(2, 32 / (SR / 2), 'high')
    mix = signal.lfilter(b, a, mix, axis=1)
    if master_lp:
        b, a = signal.butter(2, master_lp / (SR / 2))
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



def _band(n, lo, hi):
    x = rng.standard_normal(n)
    b, a = signal.butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band')
    return signal.lfilter(b, a, x)


def _hp(n, fc):
    b, a = signal.butter(2, fc / (SR / 2), 'high')
    return signal.lfilter(b, a, rng.standard_normal(n))


def kick(vel=1.0):
    n = int(0.5 * SR); t = np.arange(n) / SR
    f = 46 + 120 * np.exp(-t / 0.028)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.17)
    y += 0.35 * _band(n, 2000, 6000) * np.exp(-t / 0.004)
    return y * vel, y * vel


def clap(vel=1.0):
    n = int(0.4 * SR); t = np.arange(n) / SR
    y = np.zeros(n)
    for off in (0, 0.011, 0.022):
        i = int(off * SR); seg = _band(n - i, 900, 3200) * np.exp(-t[: n - i] / 0.018)
        y[i:] += seg
    y += _band(n, 1000, 3000) * np.exp(-t / 0.11) * 0.5 * (t > 0.022)
    return y * vel * 0.6, y * vel * 0.6


def snare(vel=1.0):
    n = int(0.4 * SR); t = np.arange(n) / SR
    y = _band(n, 1400, 9000) * np.exp(-t / 0.085) * 0.7 + np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.06) * 0.6
    return y * vel, y * vel


def hat(vel=1.0, open_=False):
    n = int((0.22 if open_ else 0.06) * SR); t = np.arange(n) / SR
    y = _hp(n, 7000) * np.exp(-t / (0.09 if open_ else 0.014))
    return y * vel * 0.5, y * vel * 0.45


def crash(vel=1.0):
    n = int(1.6 * SR); t = np.arange(n) / SR
    y = _hp(n, 3800) * np.exp(-t / 0.55) * np.minimum(1, t / 0.004)
    return y * vel * 0.45, y * vel * 0.45


def riser(dur, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; k = t / dur
    noise = _hp(n, 1800) * k ** 2.2
    sweep = np.sin(2 * np.pi * np.cumsum(260 * 8 ** k) / SR) * k ** 2 * 0.35
    y = (noise * 0.5 + sweep) * vel
    return y, y[::-1] * 0 + y


def bass_note(freq, dur, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * freq * h * t) / h for h in range(1, 6))
    b, a = signal.butter(2, 520 / (SR / 2)); y = signal.lfilter(b, a, y)
    y += 0.6 * np.sin(2 * np.pi * freq * t)
    y *= np.minimum(1, t / 0.006) * np.exp(-t / (dur * 1.6)) * env_ar(n, 0.003, min(0.05, dur / 2)) * vel
    return y, y


def marimba(freq, dur=1.4, vel=1.0, pan=0.5):
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.5)
    y += 0.4 * np.sin(2 * np.pi * freq * 4 * t) * np.exp(-t / 0.06)
    y += 0.06 * np.sin(2 * np.pi * freq * 9.2 * t) * np.exp(-t / 0.02)
    y *= np.minimum(1, t / 0.002) * vel * 1.2
    return y * (1 - pan) * 1.4, y * pan * 1.4


def snap(vel=1.0):
    n = int(0.12 * SR); t = np.arange(n) / SR
    y = _band(n, 1100, 3400) * np.exp(-t / 0.016) + 0.35 * np.sin(2 * np.pi * 700 * t) * np.exp(-t / 0.022)
    return y * vel * 0.6, y * vel * 0.52


def shaker(vel=1.0):
    n = int(0.1 * SR); t = np.arange(n) / SR
    y = lowpass(_hp(n, 3600), 8500) * np.exp(-t / 0.032) * np.minimum(1, t / 0.012)
    return y * vel * 0.3, y * vel * 0.34


def bongo(freq=330, vel=1.0):
    n = int(0.25 * SR); t = np.arange(n) / SR
    f = freq * (1 + 0.35 * np.exp(-t / 0.02))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.07) + 0.2 * _band(n, 1500, 4000) * np.exp(-t / 0.01)
    return y * vel * 0.9, y * vel * 0.9


def triangle_hit(vel=1.0):
    n = int(1.8 * SR); t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((3500, 1, 0.8), (5600, 0.4, 0.5)))
    return y * vel * 0.1, y * vel * 0.1


def chord_at(chords, t):
    for s0, e0, notes in chords:
        if s0 <= t < e0: return notes
    return chords[-1][2]


def arrange_beats(total, chords, short, bpm, groove):
    """Drums + bass (dry) and plucked/keys parts (wet). groove: 'drive' (120 bpm) or 'groove' (90 bpm)."""
    n = int(total * SR)
    dry = np.zeros((2, n)); wet = np.zeros((2, n))
    step = 60 / bpm / 4
    kicks = []
    # sections: (start, end, level) level 0 riser/none, 1 light, 2 full, 3 big, 4 half, 5 build, 6 outro
    if short:
        sec = [(0, 2.6, 0), (2.6, 4.2, 1), (4.2, 9, 3)]
        hits = [2.6, 4.2]; risers = [(0.0, 2.6), (3.2, 4.2)]
    else:
        sec = [(0, 2.4, 0), (2.4, 7, 1), (7, 15, 2), (15, 26, 2), (26, 38, 3), (38, 45, 2), (45, 55, 4),
               (55, 67, 5), (67, 71, 6), (71, 75, 0)]
        hits = [2.4, 7, 15, 26, 38, 55, 67]
        risers = [(0.0, 2.4), (6.0, 7), (14.2, 15), (25.0, 26), (37.2, 38), (54.0, 55), (64.5, 67)]
    if groove == 'bounce':
        sec[0] = (0, sec[0][1], 1)
    def level(t):
        for s0, e0, lv in sec:
            if s0 <= t < e0: return lv
        return 0
    swing = (0.07 if groove == 'groove' else 0.10) * 60 / bpm * 2 if groove in ('groove', 'bounce') else 0.0
    i = 0
    while i * step < total - 0.05:
        t = i * step; pos = i % 16; lv = level(t)
        tt = t + (swing if (groove in ('groove', 'bounce') and pos % 4 == 2) else 0)
        ch = chord_at(chords, t); root = hz(ch[0]); ups = [hz(x) * 2 for x in upper(ch)]
        if lv:
            if groove == 'drive':
                kpos = {0, 4, 8, 12} if lv in (2, 3, 5) else ({0, 8} if lv in (4, 6) else {0, 4, 8, 12} if lv == 1 else set())
                cpos = {4, 12} if lv in (2, 3, 5) else ({4, 12} if lv == 6 else set())
                hpos = set(range(0, 16, 2)) if lv in (2, 5) else (set(range(16)) if lv == 3 else ({0, 4, 8, 12} if lv == 4 else {2, 6, 10, 14}))
                if lv == 5 and t > 61: hpos = set(range(16))
                bpos = {0: 0, 3: 12, 6: 0, 8: 0, 10: 12, 12: 0, 14: 7} if lv in (2, 3, 5) else ({0: 0, 8: 0} if lv in (1, 4, 6) else {})
                apos = set(range(0, 16, 2)) if lv in (2, 5) else (set(range(16)) if lv == 3 else ({0, 4, 8, 12} if lv in (1, 4) else set()))
                spos = {6, 14} if lv in (2, 3, 5) else set()
            elif groove == 'bounce':
                kpos = {0, 8} if lv in (2, 3, 5) else ({0} if lv in (1, 4, 6) else set())
                cpos = {4, 12} if lv in (2, 3, 5, 6) else set()
                hpos = set(range(0, 16, 2)) if lv in (2, 3, 5) else ({0, 4, 8, 12} if lv in (1, 4, 6) else set())
                if lv == 3: hpos = set(range(16))
                bpos = {0: 0, 6: 0, 8: 7, 10: 12, 14: 0} if lv in (2, 3, 5) else ({0: 0, 8: 7} if lv in (1, 4, 6) else {})
                apos = set(range(0, 16, 2)) if lv in (2, 3, 5) else ({0, 4, 8, 12} if lv in (1, 4) else set())
                spos = {6, 14} if lv in (2, 3, 5) else set()
            else:
                kpos = {0, 7, 10} if lv in (2, 3, 5) else ({0, 10} if lv in (1, 4, 6) else set())
                cpos = {4, 12} if lv in (2, 3, 5, 6) else set()
                hpos = set(range(0, 16, 2)) if lv in (2, 3, 5) else ({0, 4, 8, 12} if lv in (1, 4, 6) else set())
                bpos = {0: 0, 7: 0, 10: 7} if lv in (2, 3, 5) else ({0: 0, 10: 0} if lv in (1, 4, 6) else {})
                apos = set(); spos = {6, 14} if lv in (2, 3, 5) else ({6} if lv in (1, 4) else set())
            if pos in kpos:
                put(dry, kick((0.9 if lv != 4 else 0.7) * (0.55 if groove == 'bounce' else 1)), tt, 0.85); kicks.append(tt)
            if pos in cpos:
                put(dry, snap(1.0) if groove == 'bounce' else (clap(0.9) if groove == 'drive' else snare(0.75)), tt, 0.7)
            if pos in hpos:
                if groove == 'bounce':
                    put(dry, shaker(0.8 if pos % 4 == 0 else 0.5), tt, 0.5)
                else:
                    put(dry, hat(0.7 if pos % 4 == 0 else 0.45, open_=(groove == 'drive' and lv == 3 and pos % 4 == 2)), tt, 0.55)
            if pos in bpos:
                f = root * (2 if bpos[pos] == 12 else (1.5 if bpos[pos] == 7 else 1)) * (2 if root < 50 else 1)
                put(dry, bass_note(f, step * (3 if groove == 'drive' else (1.7 if groove == 'bounce' else 2.6)), 0.9), tt, 0.8 if groove != 'bounce' else 0.62)
            if pos in apos and ups:
                f = ups[(i // 2) % len(ups) if lv != 3 else i % len(ups)]
                if groove == 'bounce':
                    put(wet, marimba(f * 0.5 * (2 if lv == 3 else 1), dur=0.9, vel=0.55, pan=0.3 + 0.4 * ((i % 4) / 3)), tt, 0.62)
                else:
                    put(wet, pluck(f * (2 if lv == 3 else 1), vel=0.5 + 0.1 * (lv == 3), pan=0.3 + 0.4 * ((i % 4) / 3)), tt, 0.4)
            if pos in spos and ups:
                for j, f in enumerate(ups):
                    if groove == 'bounce':
                        put(wet, marimba(f * 0.5, dur=0.6, vel=0.6, pan=0.4 + 0.1 * j), tt + 0.012 * j, 0.5)
                    elif groove == 'drive':
                        put(wet, pluck(f, dur=0.5, vel=0.55, pan=0.4 + 0.1 * j), tt + 0.012 * j, 0.32)
                    else:
                        put(wet, rhodes(f, dur=1.4, vel=0.5, pan=0.4 + 0.1 * j), tt + 0.012 * j, 0.4)
            if groove == 'bounce' and lv in (2, 3, 5) and pos in (7, 11, 15):
                put(dry, bongo(330 if pos != 11 else 420, 0.55), tt, 0.5)
        i += 1
    # accents on scene changes
    for k, h in enumerate(hits):
        if groove == 'bounce' and k == 0:
            continue
        if groove == 'bounce':
            put(dry, triangle_hit(1.0 if k < len(hits) - 1 else 1.3), h, 0.8)
            put(dry, kick(0.6), h, 0.7); kicks.append(h)
            glis = ['D5', 'E5', 'F#5', 'A5', 'B5', 'D6']
            for g, nm in enumerate(glis):
                put(wet, marimba(hz(nm) / 2, dur=0.8, vel=0.45), h - 0.42 + g * 0.07, 0.4)
        else:
            put(dry, crash(0.8 if k < len(hits) - 1 else 1.1), h, 0.6)
            put(dry, kick(1.0), h, 0.9); kicks.append(h)
    for a, b in ([] if groove == 'bounce' else risers):
        if b - a > 0.3:
            put(dry, riser(b - a, 0.7), a, 0.55)
    if not short:
        fin = marimba if groove == 'bounce' else pluck
        put(wet, fin(hz('D5'), dur=2.5, vel=0.8), 67.0, 0.5)
        for j, nm in enumerate(['D4', 'F#4', 'A4', 'D5']):
            put(wet, fin(hz(nm), dur=2.8, vel=0.7, pan=0.3 + 0.13 * j), 67.0 + 0.02 * j, 0.45)
    # sidechain-style duck of the melodic layer on every kick
    sc = np.ones(n)
    for kt in kicks:
        i0 = int(kt * SR); m = min(int(0.22 * SR), n - i0)
        if m > 0: sc[i0:i0 + m] *= 1 - 0.55 * np.exp(-np.arange(m) / (0.07 * SR))
    wet *= sc
    return wet, dry

def delay(buf, time, feedback=0.38, repeats=4, lp=3200):
    """Ping-pong echo: each repeat is quieter, darker and on the other side."""
    out = buf.copy(); d = int(time * SR); tap = buf.copy()
    for r in range(1, repeats + 1):
        tap = lowpass(tap[::-1], lp)
        if d * r < buf.shape[1]:
            out[:, d * r:] += tap[:, :-d * r] * feedback ** r
    return out


def epiano(freq, dur, vel=1.0, pan=0.5):
    """Soft, slow-attack electric piano for the modern styles."""
    n = int(dur * SR); t = np.arange(n) / SR
    idx = 0.9 * np.exp(-t / 0.5) + 0.12
    y = np.sin(2 * np.pi * freq * t + idx * np.sin(2 * np.pi * freq * t))
    y += 0.25 * np.sin(2 * np.pi * freq * 1.004 * t)
    y *= np.exp(-t / 1.6) * env_ar(n, 0.012, min(0.25, dur / 3)) * vel * 0.9
    return y * (1 - pan) * 1.4, y * pan * 1.4


def rim(vel=1.0):
    n = int(0.09 * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * 1750 * t) * np.exp(-t / 0.008) * 0.5 + _band(n, 1500, 4500) * np.exp(-t / 0.012)
    return y * vel * 0.5, y * vel * 0.45


def sub808(freq, dur, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f = freq * (1 + 0.5 * np.exp(-t / 0.025))
    y = np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t / (dur * 0.9))
    y *= env_ar(n, 0.006, min(0.12, dur / 3)) * vel
    return y, y


# Richer (7th and 9th) voicings for the same roots as the main chart.
VOICING = {'D': ['F#3', 'A3', 'C#4', 'E4'], 'B': ['D3', 'F#3', 'A3', 'C#4'],
           'G': ['B3', 'D4', 'F#4', 'A4'], 'A': ['G3', 'B3', 'D4', 'F#4']}


def arrange_modern(total, chords, short, kind):
    """kind 'glide': four-on-the-floor, offbeat keys. kind 'halftime': snare on three, long sub."""
    n = int(total * SR)
    dry = np.zeros((2, n)); keys = np.zeros((2, n)); lead = np.zeros((2, n))
    beat = 0.5; step = beat / 4; kicks = []
    long = total > 100  # the 144 s walkthrough: calm intro, a dip at the chapter break, a lift for the finish
    end = 7.0 if short else (total - 8.0 if long else 67.0)
    def energy(t):
        if short:
            return 1 if t < 4.0 else 2
        if long:
            return 1 if (t < 11 or 89 <= t < 93) else (3 if t >= end - 9 else 2)
        if t < 15: return 1
        if 45 <= t < 55: return 1
        return 3 if (26 <= t < 38 or 55 <= t) else 2
    i = 0
    while i * step < end - 0.01:
        t = i * step; pos = i % 16; bar = i // 16; lv = energy(t)
        ch = chord_at(chords, t); root = hz(ch[0])
        if root < 50: root *= 2
        voice = [hz(x) for x in VOICING[ch[0][:-1]]]
        sw = t + (0.018 if pos % 2 else 0)
        if kind == 'glide':
            # One steady pattern throughout: only the weight changes between sections.
            if pos % 4 == 0 and (lv > 1 or pos in (0, 8)):
                put(dry, kick(0.6), t, 0.8); kicks.append(t)
            if lv > 1 and pos in (4, 12):
                put(dry, rim(0.7), t, 0.55)
            if pos % 4 == 2:
                h = hat(0.45)
                put(dry, (lowpass(h[0], 8000), lowpass(h[1], 8000)), t, 0.34)
            if pos in (2, 10) and lv > 1:
                put(dry, sub_note(root, step * (5 if pos == 2 else 4), 0.85), t, 0.6)
            elif pos == 0 and lv == 1:
                put(dry, sub_note(root, beat * 3, 0.8), t, 0.55)
            if pos in (3, 10):
                for j, f in enumerate(voice):
                    put(keys, epiano(f, 0.6, 0.52, 0.3 + 0.13 * j), t + 0.006 * j, 0.34)
        else:
            if pos == 0 or (lv > 1 and pos == 10) or (lv == 3 and pos == 7 and bar % 2):
                put(dry, kick(0.7), t, 0.8); kicks.append(t)
            if pos == 8:
                put(dry, clap(0.55), t, 0.62); put(dry, rim(0.6), t, 0.5)
            if pos % 2 == 0:
                put(dry, hat(0.45 if pos % 4 == 0 else 0.3), t, 0.42)
            elif lv == 3 and pos in (13, 15):
                put(dry, hat(0.22), sw, 0.42)
            if pos == 0:
                put(dry, sub808(root, beat * 2.4, 0.8), t, 0.55)
            if pos == 10 and lv > 1:
                put(dry, sub808(root * 1.5, beat * 1.1, 0.6), t, 0.45)
            if pos == 0 and bar % 1 == 0:
                for j, f in enumerate(voice):
                    put(keys, epiano(f, beat * 3.6, 0.5, 0.25 + 0.16 * j), t + 0.022 * j, 0.36)
        # a sparse two-bar pluck motif, echoed
        motif = {0: 3, 3: 2, 6: 1, 22: 2, 28: 3} if kind == 'glide' else {4: 1, 7: 2, 12: 3, 20: 2}
        m = i % 32
        if lv > 1 and m in motif:
            g = 0.34 if kind == 'glide' else 0.42
            put(lead, pluck(voice[motif[m]] * 2, dur=0.9, vel=0.55, pan=0.4 + 0.2 * (m % 2)), t, g)
        i += 1
    ch = chord_at(chords, min(end, total - 0.1))
    for j, f in enumerate([hz(x) for x in VOICING[ch[0][:-1]]]):
        put(keys, epiano(f, total - end, 0.7, 0.25 + 0.16 * j), end + 0.015 * j, 0.4)
    put(dry, sub808(hz(ch[0]) * (2 if hz(ch[0]) < 50 else 1), total - end, 0.7), end, 0.45)
    wet = keys + (delay(lead, beat * 0.75, feedback=0.3, repeats=3, lp=2600) if kind == 'glide'
                  else delay(lead, beat * 0.75))
    sc = np.ones(n)
    for kt in kicks:
        i0 = int(kt * SR); m = min(int(0.3 * SR), n - i0)
        if m > 0: sc[i0:i0 + m] *= 1 - 0.45 * np.exp(-np.arange(m) / (0.1 * SR))
    return wet * sc, dry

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
elif which == 'walkthrough':
    cyc = [['D2', 'D3', 'F#3', 'A3', 'E4'], ['B1', 'B2', 'D3', 'F#3', 'C#4'], ['G2', 'D3', 'B3', 'F#4'], ['A2', 'E3', 'A3', 'D4', 'E4']]
    chords = [(0, 12, ['D2', 'D3', 'A3', 'E4'])] + [(12 * k, 12 * (k + 1), cyc[(k - 1) % 4]) for k in range(1, 11)]
    chords += [(132, 136, cyc[2]), (136, 144, ['D2', 'D3', 'F#3', 'A3', 'D4'])]
    bells = []
    total, fo, fi, short = 144, 4.0, 0.05, False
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
elif style in ('d', 'e'):
    bpm, groove = (120, 'drive') if style == 'd' else (90, 'groove')
    wet, dry = arrange_beats(total, chords, short, bpm, groove)
    render(total, chords, bells, OUT, fade_out=fo, fade_in=0.05, pad_gain=0.2, bell_gain=0.42,
           bell_fn=(pluck if style == 'd' else rhodes), extra=wet, dry_extra=dry * 0.9)
elif style == 'f':
    wet, dry = arrange_beats(total, chords, short, 120, 'bounce')
    low = [(t0, (nm[:-1] + str(int(nm[-1]) - 1)) if int(nm[-1]) >= 5 else nm, v, p) for t0, nm, v, p in bells]
    render(total, chords, low, OUT, fade_out=fo, fade_in=0.05, pad_gain=0.16, bell_gain=0.46,
           bell_fn=marimba, extra=wet, dry_extra=dry * 0.9, rev=0.3, ir_lp=3000, master_lp=9500)
elif style in ('g', 'h'):
    wet, dry = arrange_modern(total, chords, short, 'glide' if style == 'g' else 'halftime')
    render(total, chords, [], OUT, fade_out=fo, fade_in=0.05, pad_gain=0.2,
           extra=wet, dry_extra=dry * 0.8, rev=0.34,
           ir_lp=(2900 if style == 'g' else 3400), master_lp=(7600 if style == 'g' else 10500))
