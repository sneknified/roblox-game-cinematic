"""An original beat for a short trailer, made from nothing: no samples, no copyright, free to post anywhere.
python music.py out.wav --bpm 128 --drop 15 --beats 37 [--seed 1]
Before the drop: heartbeat, clock, rising noise, then one beat of silence. After it: kick, deep bass, cowbell tune, claps, end hit."""
import argparse, wave
import numpy as np
RATE = 44100

def env(n, attack, decay):
    t = np.arange(n) / RATE
    return np.minimum(t / max(attack, 1e-4), 1) * np.exp(-t / decay)
def kick(power=1.0):
    n = int(.32 * RATE); t = np.arange(n) / RATE
    return np.tanh(np.sin(2 * np.pi * (46 * t + 13 * (1 - np.exp(-t * 32)))) * 2.4 * power) * env(n, .001, .12)
def cowbell(freq):
    n = int(.24 * RATE); t = np.arange(n) / RATE
    return np.tanh((np.sign(np.sin(2 * np.pi * freq * t)) + np.sign(np.sin(2 * np.pi * freq * 1.482 * t))) * .55) * env(n, .001, .07)
def bass(freq, seconds):
    n = int(seconds * RATE); t = np.arange(n) / RATE
    return np.tanh(np.sin(2 * np.pi * freq * t) * 3.2 + .5 * np.sin(4 * np.pi * freq * t)) * np.minimum(1, (n - np.arange(n)) / 900) * np.minimum(1, np.arange(n) / 200)
def noise(rng, seconds, decay, low=False):
    n = int(seconds * RATE); x = rng.standard_normal(n)
    if low: x = np.convolve(x, np.ones(60) / 60, "same") * 6
    else: x = np.diff(x, prepend=0)
    return x * env(n, .001, decay)

def make(bpm, drop, beats, seed):
    rng, beat = np.random.default_rng(seed), 60 / bpm
    out = np.zeros(int((beats * beat + .02) * RATE))
    def put(sound, at, volume):
        i = int(at * beat * RATE)
        if 0 <= i < len(out):
            sound = sound[:len(out) - i]; out[i:i + len(sound)] += sound * volume
    root = 43.65  # F
    tune = rng.choice([0, 0, 3, 5, 7, 10, 12], 16); tune[0] = tune[8] = 12
    for b in range(drop - 1):                                   # the quiet half
        put(kick(.7), b, .55 if b % 2 == 0 else .3); put(kick(.5), b + .28, .22)
        put(noise(rng, .03, .008), b + .5, .22)
        if b >= drop // 2:
            for k in range(4 if b >= drop - 4 else 2): put(noise(rng, .04, .012), b + k / (4 if b >= drop - 4 else 2), .1 + .22 * b / drop)
    n = int((drop - 1) * beat * RATE); t = np.arange(n) / RATE
    drone = np.sin(2 * np.pi * root * t) + .5 * np.sin(2 * np.pi * root * 1.5 * t + np.sin(t * 2)); out[:n] += drone * np.linspace(.1, .2, n)
    n = int(6 * beat * RATE); rise = np.diff(rng.standard_normal(n), prepend=0) * np.linspace(0, 1, n) ** 2.4
    t = np.arange(n) / RATE; rise = rise * .16 + np.sin(2 * np.pi * np.cumsum(np.linspace(180, 900, n)) / RATE) * np.linspace(0, .13, n)
    put(rise, drop - 7, 1.0)
    put(kick(2), drop, 1.0); put(noise(rng, 2.2, .7, True), drop, .8)           # the drop
    for b in range(drop, beats - 1):
        k = b - drop
        put(kick(1.3), b, .85); put(bass(root * (1 if k % 8 < 4 else 2 ** (3 / 12) if k % 8 < 6 else 2 ** (-2 / 12)), beat * .8), b + .12, .34)
        if k % 2: put(noise(rng, .2, .055), b, .42)
        for h in (.5, .75 if k % 4 == 3 else .5): put(noise(rng, .05, .014), b + h, .2)
        for half in range(2):
            step = tune[(k * 2 + half) % 16]
            if (k * 2 + half) % 8 not in (3, 6): put(cowbell(root * 12 * 2 ** (step / 12)), b + half / 2, .3)
    put(kick(2), beats - 1, 1.0); put(noise(rng, 1.4, .4, True), beats - 1, .6)
    out = np.tanh(out * 1.15); out /= np.abs(out).max() / .89
    out[-600:] *= np.linspace(1, 0, 600)
    return out

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("out"); p.add_argument("--bpm", type=float, default=128); p.add_argument("--drop", type=int, default=15)
    p.add_argument("--beats", type=int, default=37); p.add_argument("--seed", type=int, default=1); a = p.parse_args()
    if not 2 <= a.drop < a.beats - 2: p.error("the drop must come after beat 2 and at least 3 beats before the end")
    x = (make(a.bpm, a.drop, a.beats, a.seed) * 32767).astype("<i2")
    with wave.open(a.out, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(x.tobytes())
    print(f"{a.out}: {len(x) / RATE:.2f} s, one beat = {60 / a.bpm:.4f} s, drop at {a.drop * 60 / a.bpm:.2f} s")
