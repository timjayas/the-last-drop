import sys, wave, math
import numpy as np

F = 48000
audio = np.zeros((30 * F, 2))
rng = np.random.default_rng(53)


def put(start, y, vol, pan=0):
    pos = round(F * start)
    y = y[: max(0, len(audio) - pos)] * vol
    if len(y) == 0:
        return
    audio[pos : pos + len(y)] += y[:, None] * np.array([np.sqrt(1 - pan), np.sqrt(1 + pan)])


def seconds(d):
    return np.arange(round(d * F)) / F


def fade(t, in_=0.003, out=0.05):
    return np.minimum(t / in_, 1) * np.minimum((t[-1] - t) / out, 1)


def osc(hz):
    return np.sin(np.cumsum(hz) * 2 * np.pi / F)


def noise(t, hz=6000):
    return np.interp(
        t,
        np.arange(0, t[-1] + 2 / hz, 1 / hz),
        rng.normal(0, 1, int(t[-1] * hz) + 3)[: len(np.arange(0, t[-1] + 2 / hz, 1 / hz))],
    )


def pop(s, pitch=350, a=0.12, pan=0, d=0.123, rev=False):
    t = seconds(d)
    u = t / d
    freq = pitch * (0.65 + 1.33 * u**0.77 + 0.045 * noise(t, 140))
    ph = osc(freq)
    y = (ph + 0.19 * osc(freq * 2.04) + 0.08 * noise(t, 2300)) * np.sin(np.pi * u) ** 1.9
    put(s, y[::-1] if rev else y, a, pan)


def click(s, a=0.06, p=1400, pan=0):
    t = seconds(0.062)
    y = (noise(t, 11800) * 0.5 + np.sin(t * p * 6.28) * 0.58 + np.sin(t * p * 2.27)) * np.exp(
        -116 * t
    )
    put(s, y * fade(t, 0.0004, 0.002), a, pan)


def ping(s, hz, vol=0.1, pan=0.0):
    t = seconds(0.95)
    y = (
        np.sin(t * hz * 6.283)
        + 0.27 * np.sin(t * hz * 12.5664) * np.exp(-6 * t)
        + 0.115 * np.sin(t * hz * 25.23) * np.exp(-12 * t)
    ) * np.exp(-5.4 * t)
    put(s, y * fade(t, 0.002), vol, pan)


def swoop(s, a=0.16, d=0.3):
    t = seconds(d)
    u = t / d
    n = noise(t, 1180) * 0.55 + noise(t, 8100) * 0.11
    y = (n + osc(85 + 185 * u**2) * 0.32) * np.sin(np.pi * u**1.8) ** 2
    put(s - d * 0.79, y * (1 - u), a, -0.6)
    put(s - d * 0.79, y * u, a, 0.6)


def thunk(s, a=0.23, pitch=72):
    t = seconds(0.43)
    y = osc(pitch + 125 * np.exp(-t * 35)) * np.exp(-14 * t) + 0.29 * noise(t, 1600) * np.exp(
        -76 * t
    )
    put(s, y * fade(t, 0.001, 0.02), a)


def squish(s, d, a, pan=0):
    t = seconds(d)
    w = noise(t, 28)
    freq = 175 + 45 * np.sin(22 * t) + 55 * w + 36 * noise(t, 190)
    n = noise(t, 1930)
    y = (0.44 * osc(freq) + 0.34 * osc(2.26 * freq) + 0.35 * n + 0.06 * noise(t, 10000)) * (
        1 + 0.27 * w
    )
    put(s, y * fade(t, 0.044, 0.08), a, pan)
    for q in np.arange(0.0, d - 0.04, 0.071):
        pop(
            s + q,
            rng.uniform(135, 650),
            rng.uniform(0.22, 0.63) * a,
            pan + rng.uniform(-0.15, 0.15),
            rng.uniform(0.042, 0.098),
        )


def bass(s, hz, v):
    t = seconds(0.47)
    y = (
        np.sin(6.283 * t * hz) + 0.23 * np.sin(12.566 * t * hz) + 0.1 * np.sin(18.85 * t * hz)
    ) * np.exp(-6 * t)
    put(s, y * fade(t, 0.013), v)


# Soft air bed and synchronized physical cues. No samples from the reference.
t = seconds(30)
put(0, noise(t, 370) * fade(t, 0.20, 0.15), 0.008)


def leak(s, d, a, pan):
    t = seconds(d)
    env = np.sin(np.pi * t / d) ** 1.4
    put(
        s,
        env
        * (
            noise(t, 1500) * 0.36
            + noise(t, 6500) * 0.12
            + osc(110 + 70 * t / d + 0.5 * noise(t, 14)) * 0.21
        ),
        a,
        pan,
    )


def snap(s, a, pan):
    t = seconds(0.51)
    put(
        s,
        (noise(t, 4200) * 0.55 + noise(t, 680) * 0.36 + osc(205 + 46 * noise(t, 130)) * 0.49)
        * np.exp(-12 * t)
        * fade(t, 0.002, 0.02),
        a,
        pan,
    )
    pop(s + 0.015, 135, a * 1.12, pan, 0.164)
    for j in range(14):
        p = rng.uniform(-0.41, 0.41)
        pop(
            s + 0.11 + rng.uniform(0.01, 0.37),
            rng.uniform(310, 1100),
            rng.uniform(0.16, 0.42) * a,
            pan + p,
            0.036 + rng.uniform(0, 0.045),
        )


def rise(s, d):
    t = seconds(d)
    put(
        s,
        osc(95 + 237 * (t / d) ** 3 + 6 * noise(t, 55))
        * fade(t, 0.155, 0.05)
        * (0.23 + 0.77 * t / d),
        0.075,
    )


for z in [4, 8.5, 12.5, 16.5, 21.5, 26]:
    swoop(z, 0.29, 0.37)
    thunk(z, 0.195, 68)
for s in [0.05, 4.45, 8.74, 16.75, 26.45]:
    click(s, 0.12, 905)
    pop(s + 0.045, 192, 0.13, -0.1, 0.194, True)
for s, d, pan in [
    (0.06, 2.18, 0.17),
    (4.53, 2.38, 0),
    (8.67, 2.59, 0.08),
    (16.84, 2.26, -0.35),
    (16.94, 2.18, 0.36),
    (26.53, 1.58, 0),
]:
    leak(s, d, 0.08, pan)
    rise(s, d)
    squish(s + 0.47, d - 0.45, 0.103, pan)
for s, p in [(2.23, 0.21), (6.9, -0.1), (11.23, 0.33), (19.14, -0.39)]:
    snap(s, 0.31, p)
for i in range(6):
    click(4.1 + i * 0.048, 0.105, 1174 + i * 143, -0.67 + i * 0.21)
ping(7.59, 739.99, 0.149, 0.23)
ping(7.72, 987.77, 0.093, 0.23)
for j in range(48):
    click(
        12.6 + 2.99 * np.arccos(1 - 2 * j / 48) / np.pi,
        0.089,
        1120 + j * 22 + rng.uniform(-150, 150),
        -0.32 + j / 75,
    )
swoop(14.58, 0.172, 0.71)
for j, f in enumerate([587.33, 880, 1174.66]):
    ping(15.66 + j * 0.105, f, 0.096, 0.1)
pop(19.24, 294, 0.18, 0.42, 0.21)
ping(20.21, 740, 0.118, 0.39)
ping(20.36, 987.77, 0.083, 0.37)
for j in range(87):
    click(
        21.52 + 2.65 * np.arccos(1 - 2 * j / 87) / np.pi,
        0.05 + j * 0.0004,
        1400 + rng.uniform(-390, 590),
        (-1) ** j * 0.38,
    )
for j, f in enumerate([493.88, 739.99, 987.77]):
    ping(24.12 + j * 0.12, f, 0.127)
thunk(24.13, 0.154)
pop(28.17, 302, 0.229, 0.07, 0.246)
squish(28.06, 0.39, 0.14, 0.11)
pop(28.44, 402, 0.115, 0.17, 0.105)
for j, f in enumerate([659.25, 987.77, 1318.51]):
    ping(28.78 + j * 0.109, f, 0.123)
# Leave the cap comparison cues in sync when inserting the shake test.
pos = int(12.21 * F)
insert = np.zeros((8 * F, 2))
audio = np.concatenate([audio[:pos], insert, audio[pos:]])
t = seconds(8)
put(12.21, noise(t, 370) * fade(t, 0.03, 0.04), 0.008)
swoop(12.5, 0.245, 0.30)
thunk(12.50, 0.16, 81)
for j, s in enumerate([13.75, 15.07, 16.39]):
    swoop(s - 0.046, 0.25, 0.32)
    thunk(s, 0.17, 70 + 8 * j)
    squish(s - 0.065, 0.225, 0.16, 0.41)
    pop(s + 0.047, 186 + 32 * j, 0.135, 0.41, 0.14)
    click(s + 0.022, 0.11, 1420, 0.31)
ping(16.61, 880, 0.095, 0.21)
for s, p in [(17.43, -0.52), (17.49, 0.52)]:
    click(s, 0.161, 1350, p)
    click(s + 0.19, 0.187, 882, p)
    pop(s + 0.024, 302, 0.081, p, 0.13, True)
leak(17.78, 0.66, 0.17, -0.47)
squish(18.04, 0.91, 0.129, 0.37)
snap(18.98, 0.272, 0.35)
pop(19.32, 290, 0.136, 0.35, 0.14)
ping(19.69, 587, 0.075, 0.15)
# Preserve the shake demonstration and score the new design reveal and two tests.
first = audio[: round(20.20 * F)].copy()
cap_pass = audio[round(20.2 * F) : round(24.14 * F)].copy()
audio = np.zeros((50 * F, 2))
audio[: len(first)] = first
audio[round(25.20 * F) : round(25.20 * F) + len(cap_pass)] += cap_pass
t = seconds(29.8)
put(20.20, noise(t, 350) * fade(t, 0.04, 0.4), 0.009)
for z in (20.5, 29.5, 34.5, 39.5, 45.5):
    swoop(z, 0.28, 0.39)
    thunk(z, 0.182, 65)
click(21.31, 0.125, 1840, -0.31)
swoop(22.10, 0.14, 0.7)
ping(22.16, 587, 0.093, 0.37)
leak(22.65, 2.11, 0.115, 0.25)
for j in range(5):
    pop(23.13 + 0.26 * j, 312 - j * 23, 0.065, 0.4, 0.125, True)
ping(24.85, 880, 0.129)
for q in [30.22, 34.76, 45.87]:
    s = 1 if q == 34.76 else 0.87
    click(q, 0.12, 1120)
    leak(q, 1.5 * s, 0.115, -0.41)
    squish(q + 0.44, 1.18 * s, 0.13, 0.35)
    pop(q + 1.41 * s, 241, 0.17, 0.28, 0.16)
    pop(q + 1.55 * s, 455, 0.13, 0.35, 0.112)
ping(32.18, 659, 0.097, 0.23)
ping(32.33, 988, 0.102, 0.23)
rise(34.87, 1.79)
snap(36.81, 0.26, -0.42)
click(37.54, 0.12, 1320, -0.36)
ping(38.08, 739, 0.084, 0.35)
for j in range(96):
    click(
        39.57 + 3.02 * np.arccos(1 - 2 * j / 96) / np.pi,
        0.052 + j * 0.00024,
        1190 + rng.uniform(-350, 600),
        (-1) ** j * 0.35,
    )
for j, f in enumerate([523.25, 659.26, 783.99, 1046.5]):
    ping(42.69 + j * 0.117, f, 0.118)
thunk(42.66, 0.16)
pop(48.11, 295, 0.128, 0.19, 0.19)
for j, f in enumerate([659.25, 987.77, 1318.51]):
    ping(48.67 + j * 0.109, f, 0.109)
audio[1728:] += audio[:-1728, ::-1] * 0.092
audio[6048:] += audio[:-6048, ::-1] * 0.083
audio = np.tanh(audio * 2.1)
audio *= 0.88 / np.max(np.abs(audio))
audio[-4800:] *= np.linspace(1, 0, 4800)[:, None]
with wave.open("ketchup.wav", "wb") as w:
    w.setparams((2, 2, F, 0, "NONE", "NONE"))
    w.writeframes((audio * 32767).astype("<i2").tobytes())
