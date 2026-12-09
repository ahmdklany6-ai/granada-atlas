"""Presentation · sound for the "Where do people go?" video (moving_vans.py) (owner, 9 Dec 2026: "add sounds: a car that starts, with
the engine and the shaking; cars that drive and move away, like weeee; and horns").

Every sound is synthesised here (no recordings, so nothing to license or credit):
- a starter motor that cranks, an engine that catches and revs as the vans lift off, idles with the body shaking and rattling, then
  pulls away through two gears and fades into the distance;
- cars passing close by with the Doppler shift (the "weeee": the pitch drops as they go by) and fading as they drive away; a few
  sporty ones at high revs for the strong "neeeeow";
- single, double and triple honks (dual-tone and single-tone horns), one of them on a passing car (so it bends with the Doppler);
- a faint city in the background all along, and a bed of distant traffic that follows how much moves in the video (frame
  differences), so the street is busy while the vans fly and goes quiet once they have landed.
Engines: firing pulses at the cylinders' rate (4 cylinders, slightly unequal, a little jitter) through exhaust/body resonances, plus
mechanical noise and saturation that grows with the load. Passing cars: the source is read at t − R(t)/c (R = distance), which gives
the Doppler shift; the level falls as 1/R, the air takes the high end with distance, and the stereo pan follows the car.

Usage: python3 tools/ex22_pages/van_sounds.py <video.mp4> <out dir>   env SEED (default 7), STEMS=1 (also each kind of sound alone)
Writes <out>/van_sounds.wav (48 kHz stereo, 16 bit), <out>/van_sounds.m4a and <out>/<video name>_sound.mp4 (the video stream copied as
it is, AAC 256 kb/s). Not part of the site or of the tests."""
import os, sys, subprocess
import numpy as np
from scipy import signal, ndimage
from scipy.io import wavfile

VID, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
SR, C = 48000, 343.0
rng = np.random.default_rng(int(os.environ.get('SEED', 7)))

# ---- the video: its length and how much moves in every frame
DUR = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', VID]).decode())
N = int(round(DUR * SR))
raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', VID, '-vf', 'scale=192:108,format=gray', '-f', 'rawvideo', '-'])
fr = np.frombuffer(raw, np.uint8).reshape(-1, 108, 192).astype(np.int16)
FPS = len(fr) / DUR
mot = np.r_[0, (np.abs(np.diff(fr, axis=0)) > 12).sum((1, 2))].astype(float)
on = np.nonzero(mot > 2)[0]; T_ON, T_OFF = on[0] / FPS, on[-1] / FPS
print(f'video {DUR:.2f} s, {len(fr)} frames; motion from {T_ON:.2f} s to {T_OFF:.2f} s')


# ---- small tools
def sos(kind, f, order=2): return signal.butter(order, f, kind, fs=SR, output='sos')
def bp(x, lo, hi, order=2): return signal.sosfilt(sos('bandpass', [lo, hi], order), x)
def lp(x, f, order=2): return signal.sosfilt(sos('lowpass', f, order), x)
def hp(x, f, order=2): return signal.sosfilt(sos('highpass', f, order), x)
def peak(x, f, q): b, a = signal.iirpeak(f, q, fs=SR); return signal.lfilter(b, a, x)
def white(n): return rng.standard_normal(n)
def pink(n): return signal.lfilter([0.049922035, -0.095993537, 0.050612699, -0.004408786], [1, -2.494956002, 2.017265875, -0.522189400], white(n))
def brown(n): return hp(np.cumsum(white(n)), 18)
def rms(x): return float(np.sqrt(np.mean(x ** 2))) + 1e-12
def norm(x): return x / (np.max(np.abs(x)) + 1e-12)
def slow(n, f=2.0): return norm(lp(white(n), f, 1))
def knots(t, pts): return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
def fade(n, a, b):                                               # raised-cosine fade in over a samples and out over b samples
    w = np.ones(n); a, b = min(a, n // 2), min(b, n // 2)
    if a: w[:a] = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, a))
    if b: w[-b:] = 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, b))
    return w


activity = np.interp(np.arange(N) / SR, (np.arange(len(mot)) + 0.5) / FPS, mot)
activity = signal.fftconvolve(activity, np.hanning(int(0.5 * SR)), 'same'); activity = np.clip(activity / activity.max(), 0, 1)

# ---- engines
KINDS = {'car': dict(res=[(75, 1.4, 1.0), (170, 2.2, .75), (430, 3, .35), (1150, 4, .16), (2700, 5, .06)], mech=.10, drive=1.6),
         'sport': dict(res=[(120, 1.4, .7), (290, 2, .85), (720, 3, .55), (1800, 4, .30), (3600, 5, .12)], mech=.08, drive=2.4),
         'van': dict(res=[(55, 1.3, 1.0), (125, 2, .8), (320, 2.5, .4), (950, 3, .28), (2300, 4, .12)], mech=.35, drive=1.3)}


def engine(rpm, load, kind='car', pulses=False):
    """4-cylinder 4-stroke: two firings per revolution, each a short pressure pulse rung through the exhaust and body resonances."""
    K = KINDS[kind]; n = len(rpm)
    ph = np.cumsum(rpm / 60 * 2) / SR
    idx = np.nonzero(np.diff(np.floor(ph)) > 0)[0] + 1
    amp = np.array([1.0, .84, 1.1, .92])[np.arange(len(idx)) % 4] * rng.normal(1, .1, len(idx)) * (.3 + .7 * load[idx])
    x = np.zeros(n); x[idx] = amp
    tt = np.arange(int(.006 * SR)) / SR; tau = .0009
    y = signal.fftconvolve(x, (tt / tau) * np.exp(1 - tt / tau))[:n]
    s = .6 * lp(y, 260)
    for fc, q, g in K['res']: s += g * peak(y, fc, q)
    e = signal.fftconvolve(x, np.exp(-np.arange(int(.03 * SR)) / (.008 * SR)))[:n]
    mech = bp(white(n), 1500, 5500) * e; s += K['mech'] * mech * rms(s) / rms(mech)
    s /= np.percentile(np.abs(s), 99.5) + 1e-12
    g = K['drive'] * (.6 + .8 * load)
    s = norm(np.tanh(g * s) / np.tanh(g))
    return (s, idx) if pulses else s


def tyres(n, v):
    t = bp(pink(n), 250, 1600) + .25 * bp(white(n), 2500, 7000)
    return t / rms(t) * np.clip(np.asarray(v) / 30, 0, 1.6) ** 2


def horn(pattern, freqs):
    """An electric horn: a buzzing diaphragm (rich harmonics, slight 31 Hz wobble) through the horn's resonances, a little overdriven."""
    segs = {'short': [(0, .24)], 'double': [(0, .14), (.23, .17)], 'long': [(0, .7)], 'triple': [(0, .12), (.2, .12), (.4, .5)]}[pattern]
    out = np.zeros(int((segs[-1][0] + segs[-1][1] + .1) * SR))
    for s0, d in segs:
        m = int(d * SR); t = np.arange(m) / SR; tone = np.zeros(m)
        for f in freqs:
            ph = 2 * np.pi * np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 31 * t))) / SR
            tone += sum(np.sin(h * ph) / h ** .9 for h in range(1, 15) if h * f < 9000)
        tone = .3 * tone + peak(tone, 1200, 2.5) + .7 * peak(tone, 2600, 3.5)
        tone = np.tanh(2.2 * norm(tone)) * np.clip(t / .012, 0, 1) * np.clip((d - t) / .035, 0, 1)
        out[int(s0 * SR):int(s0 * SR) + m] += tone
    return norm(out)


# ---- placing a sound in space: distance, Doppler, air, stereo. Every kind of sound has its own stereo bus (levels in MIX below).
BUS = {}
def bus(name): return BUS.setdefault(name, np.zeros((2, N)))
I_TRAFFIC = int(T_ON * SR)                                       # the street wakes up when the first van lifts off


def place(src, t0, pos, i0, i1, gain, dref, air=45.0, to='pass', fin=.25):
    """src starts at time t0; pos(t) -> (x right, y ahead) in metres; read at the emission time t - R/c (the Doppler shift)."""
    i0, i1 = max(0, i0), min(N, i1)
    if i1 - i0 < SR // 20: return
    t = np.arange(i0, i1) / SR; x, y = pos(t); Rd = np.hypot(x, y)
    s = np.interp(t - Rd / C, t0 + np.arange(len(src)) / SR, src, left=0, right=0)
    hi = hp(s, 1800); s = (s - hi) + hi * np.exp(-Rd / air)
    a = gain * np.minimum(1, dref / Rd) * fade(len(t), int(fin * SR), int(.35 * SR))
    th = (np.clip(x / Rd, -1, 1) + 1) * np.pi / 4
    B = bus(to); B[0, i0:i1] += s * a * np.cos(th); B[1, i0:i1] += s * a * np.sin(th)


def pan_static(src, t0, p, gain, to='horn'):
    i0 = int(t0 * SR); n = min(len(src), N - i0); th = (p + 1) * np.pi / 4
    B = bus(to); B[0, i0:i0 + n] += src[:n] * gain * np.cos(th); B[1, i0:i0 + n] += src[:n] * gain * np.sin(th)


def pass_by(tc, v, d, sgn, kind, rpm0, gain, before=None, after=None, honk=None, tyre=.55, accel=.06, to='pass'):
    before = before or min(4.0, 150 / v); after = after or min(4.0, 150 / v)
    i0, i1 = max(I_TRAFFIC, int((tc - before) * SR)), int((tc + after) * SR)
    t0 = i0 / SR - .7; n = i1 - i0 + int(.7 * SR); ts = t0 + np.arange(n) / SR
    rpm = rpm0 * (1 + accel * (ts - tc) / max(before, after)) * (1 + .015 * np.sin(2 * np.pi * .7 * ts + rng.uniform(0, 6)))
    src = engine(rpm, np.full(n, .75), kind) + tyre * tyres(n, v) * .35
    if honk:                                                     # a honk from this very car: it bends with the Doppler shift
        h = horn(*honk[1:]); j = int((honk[0] - t0) * SR); src[j:j + len(h)] += 1.4 * h[:max(0, n - j)]
    place(src, t0, lambda t: (sgn * v * (t - tc), np.full_like(t, d)), i0, i1, gain, d, to=to)


# ---- 1. one car starts: solenoid click, starter cranking, the engine catches and revs (as the vans lift off), idles shaking, pulls away
def car_start():
    n = int(9.2 * SR); t = np.arange(n) / SR
    CATCH = max(.6, T_ON - .14)                                  # the engine catches just before the first van lifts off
    # starter: a motor whine slowed by each compression stroke (~7.5 per second), gear whirr, a chuff per stroke
    s0, s1 = .12, CATCH + .06
    m = (t >= s0) & (t < s1); ts = t[m] - s0
    comp = (.5 + .5 * np.cos(2 * np.pi * 7.5 * ts)) ** 3
    ramp = np.clip(ts / .06, 0, 1)
    fw = 165 * (1 - .18 * comp) * (.4 + .6 * ramp)
    ph = 2 * np.pi * np.cumsum(fw) / SR
    whine = sum(np.sin(h * ph) / h ** 1.2 for h in range(1, 11))
    whine = bp(whine, 90, 4000) * (.45 + .55 * comp) + .35 * bp(white(len(ts)), 1800, 4200) * (.4 + .6 * comp)
    chuff = np.zeros(len(ts)); chuff[np.nonzero(np.diff(np.floor(7.5 * ts + .5)) > 0)[0] + 1] = 1
    whine += 3.0 * peak(signal.fftconvolve(chuff, np.hanning(int(.02 * SR)))[:len(ts)], 90, 2)
    st = np.zeros(n); st[m] = norm(whine) * fade(len(ts), int(.01 * SR), int(.06 * SR)) * .75
    k = int(.10 * SR); click = np.zeros(n)                      # solenoid click + clunk
    click[k:k + int(.004 * SR)] = bp(white(int(.004 * SR)), 2000, 6000)
    click[k:k + int(.06 * SR)] += .8 * np.sin(2 * np.pi * 120 * np.arange(int(.06 * SR)) / SR) * np.exp(-np.arange(int(.06 * SR)) / (.012 * SR))
    st += click * .6
    # the engine
    c = CATCH
    rpm = knots(t, [(0, 250), (c, 250), (c + .06, 700), (c + .14, 1500), (c + .28, 2600), (c + .39, 2300), (c + .59, 1300), (c + .84, 900),
                    (c + .99, 820), (c + 1.14, 860), (3.15, 860), (3.3, 1100), (4.35, 3600), (4.45, 2300), (5.9, 3900), (6.0, 2600), (9.2, 3600)])
    rpm = rpm + 25 * slow(n, 1.5) * ((t > c + 1.0) & (t < 3.2))
    load = knots(t, [(0, .6), (c, .6), (c + .28, 1.0), (c + .34, .15), (c + .84, .25), (3.15, .3), (3.3, .9), (4.35, .9), (4.4, .2),
                     (4.5, .85), (5.9, .85), (5.95, .2), (6.05, .7), (9.2, .7)])
    eng, idx = engine(rpm, load, 'car', pulses=True)
    eng *= (t >= c) * np.clip((t - c) / .02, 0, 1)
    # the shaking: the idle rocks at the crank's rate; the body rattles on some firings; a thump as the engine catches
    crank = 2 * np.pi * np.cumsum(rpm / 60) / SR
    idle = np.clip((t - (c + .6)) / .3, 0, 1) * np.clip((3.4 - t) / .3, 0, 1)
    eng *= 1 + .22 * idle * np.sin(crank)
    rat = np.zeros(n); pick = idx[rng.random(len(idx)) < .3]
    rat[pick] = 1; rat *= (t > c) & (t < 3.6)
    rat = signal.fftconvolve(rat, np.exp(-np.arange(int(.03 * SR)) / (.006 * SR)))[:n] * bp(white(n), 2500, 6000)
    eng += .10 * norm(rat) * (1 + 1.5 * (np.abs(t - c - .1) < .3))
    j = int(c * SR); th = np.zeros(n); L_ = int(.4 * SR)
    th[j:j + L_] = lp(white(L_), 90) * np.exp(-np.arange(L_) / (.09 * SR)); eng += .9 * norm(th)
    src = st + .9 * eng + .25 * tyres(n, knots(t, [(0, 0), (3.2, 0), (4.4, 8), (6, 15), (9.2, 22)]))
    # where it is: 3.5 m ahead, a little right; from 3.2 s it pulls away, accelerating, a little to the right
    def pos(tt):
        a = np.clip(tt - 3.2, 0, None); yy = 3.5 + .5 * 4.2 * a ** 2
        return 1.0 + .12 * (yy - 3.5), yy
    place(src, 0.0, pos, 0, n, .78, 3.5, air=60, to='start', fin=0)


car_start()

# ---- 2. cars passing close by: (time of closest pass, speed m/s, distance m, direction, kind, rpm, gain, honk)
PASSES = [(2.2, 24, 4.5, -1, 'car', 2900, .55, None), (3.3, 46, 3.5, +1, 'sport', 6200, .85, None),
          (4.6, 18, 5.0, -1, 'van', 2100, .55, None), (5.7, 26, 4.0, +1, 'car', 3100, .60, (5.45, 'double', (440, 525))),
          (6.9, 48, 3.2, -1, 'sport', 6600, .90, None), (8.1, 25, 4.5, -1, 'car', 2800, .55, None),
          (9.2, 44, 3.6, +1, 'sport', 6000, .80, None), (10.4, 22, 5.0, -1, 'car', 2600, .50, None),
          (11.6, 17, 4.8, +1, 'van', 2000, .50, None), (12.8, 27, 4.2, -1, 'car', 3200, .55, None)]
for tc, v, d, sgn, kind, rpm0, g, honk in PASSES:
    if tc < T_OFF + 1.0: pass_by(tc, v, d, sgn, kind, rpm0, g, honk=honk, tyre=.3 if kind == 'sport' else .55)
# the last one drives off into the distance after the last van has landed
pass_by(min(13.9, T_OFF - .6), 40, 4.0, +1, 'sport', 5800, .70, after=3.8, tyre=.3)

# ---- 3. horns (time, pattern, tones, pan, gain)
for t0, pat, fq, p, g in [(2.7, 'short', (415, 500), -.55, .50), (4.9, 'double', (440,), .6, .45), (7.6, 'long', (392, 470), -.15, .42),
                          (9.8, 'double', (480, 570), -.6, .42), (11.9, 'triple', (415, 500), .45, .45), (13.4, 'short', (440,), .1, .25)]:
    if t0 < T_OFF + .5: pan_static(horn(pat, fq), t0, p, g)

# ---- 4. distant traffic that follows the motion in the video
for _ in range(46):
    tc = float(np.interp(rng.random(), np.cumsum(activity) / activity.sum(), np.arange(N) / SR))
    if not (T_ON + .2 < tc < T_OFF - .2): continue
    v = rng.uniform(10, 20)
    pass_by(tc, v, rng.uniform(14, 55), rng.choice([-1, 1]), rng.choice(['car', 'car', 'car', 'van']), rng.uniform(1700, 3300),
            rng.uniform(.05, .12), before=3.0, after=3.0, to='traffic')
bed = .10 * norm(lp(brown(N), 180)) + .035 * norm(bp(pink(N), 350, 2200))
B = bus('traffic'); B[0] += bed * activity * (.9 + .1 * slow(N, .3)); B[1] += bed[::-1] * activity * (.9 + .1 * slow(N, .3))
B *= np.clip(activity / .5, 0, 1)                                # the street fills up and empties with the vans (the starting car stays clear)
# a faint city in the background for the whole video (so the start and the end are not dead silence)
air = [.6 * norm(lp(brown(N), 220)) + .25 * norm(bp(pink(N), 300, 2500)) for _ in range(2)]
B = bus('air'); B += .05 * np.stack(air) * fade(N, int(.4 * SR), 0) * (.85 + .15 * slow(N, .25))

# ---- master: the buses at their levels, a little reverb from the street's walls, gentle compression, peak at -1 dBFS, fade out
MIX = {'start': 1.25, 'pass': 1.0, 'horn': 1.4, 'traffic': .6, 'air': 1.8}
for k, B in BUS.items():
    print('%-8s' % k, ' '.join('%d:%.0f/%.0f' % (s_, 20 * np.log10(rms(B[0, s_ * SR:(s_ + 1) * SR])), 20 * np.log10(rms(B[1, s_ * SR:(s_ + 1) * SR])))
                                for s_ in range(int(DUR))))
dry = sum(MIX[k] * B for k, B in BUS.items())
tt = np.arange(int(1.0 * SR)) / SR
irs = [lp(white(len(tt)), 4500) * np.exp(-tt / .12) for _ in range(2)]
for ir in irs: ir[:int(.012 * SR)] = 0; ir /= np.sqrt(np.sum(ir ** 2))
mix = dry + .18 * np.stack([signal.fftconvolve(dry[c], irs[c])[:N] for c in range(2)])
env = np.sqrt(lp(mix[0] ** 2 + mix[1] ** 2, 8, 1).clip(1e-12))
thr = np.percentile(env, 90); gr = np.where(env > thr, (env / thr) ** (1 / 3 - 1), 1.0)
mix *= lp(gr, 20, 1)
pk = np.max(np.abs(mix), axis=0); lim = np.percentile(pk, 99.9)  # a peak limiter (5 ms look-ahead): rare sharp peaks do not set the level
g = ndimage.minimum_filter1d(np.minimum(1, lim / np.maximum(pk, 1e-9)), int(.01 * SR) + 1)
mix *= ndimage.uniform_filter1d(g, int(.005 * SR))
scale = 10 ** (-1.5 / 20) / np.max(np.abs(mix)); mix *= scale                # -1.5 dBFS: room for the AAC encoder
mix *= fade(N, int(.005 * SR), int(1.2 * SR))
if os.environ.get('STEMS'):                                      # each bus on its own (same scale, no compression), to set levels by ear
    for k, B in BUS.items(): wavfile.write(os.path.join(OUT, 'stem_%s.wav' % k), SR, np.clip(MIX[k] * B.T * scale, -1, 1).astype(np.float32))
wav = os.path.join(OUT, 'van_sounds.wav')
wavfile.write(wav, SR, (mix.T * 32767).astype(np.int16))
print('written', wav, f'{N / SR:.2f} s; rms L {rms(mix[0]):.3f} R {rms(mix[1]):.3f}')

name = os.path.splitext(os.path.basename(VID))[0]
mp4 = os.path.join(OUT, name + '_sound.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', VID, '-i', wav, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy', '-c:a', 'aac',
                '-b:a', '256k', '-ar', '48000', '-shortest', '-movflags', '+faststart', mp4], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'aac', '-b:a', '256k', os.path.join(OUT, 'van_sounds.m4a')], check=True)
print('written', mp4)
