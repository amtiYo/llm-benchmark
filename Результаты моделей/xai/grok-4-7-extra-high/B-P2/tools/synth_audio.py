#!/usr/bin/env python3
"""Procedural 48 kHz 16-bit mono WAVs. No third-party deps."""
import math
import random
import struct
import wave
from pathlib import Path

SR = 48000
OUT = Path(__file__).resolve().parents[1] / "AshenCoast" / "Content" / "Raw" / "Audio"
OUT.mkdir(parents=True, exist_ok=True)


def clamp(x):
    return max(-1.0, min(1.0, x))


def write_wav(name, samples, volume=0.9):
    peak = max(1e-6, max(abs(s) for s in samples))
    scale = volume / peak
    path = OUT / name
    with wave.open(str(path), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        frames = bytearray()
        for s in samples:
            v = int(clamp(s * scale) * 32767)
            frames += struct.pack("<h", v)
        w.writeframes(frames)
    print(name, len(samples) / SR)


def noise(n, rng):
    return [rng.uniform(-1, 1) for _ in range(n)]


def lowpass(x, coeff):
    y = 0.0
    out = []
    for s in x:
        y += coeff * (s - y)
        out.append(y)
    return out


def highpass(x, coeff):
    # one-pole complement
    lp = lowpass(x, coeff)
    return [a - b for a, b in zip(x, lp)]


def env(n, attack, decay):
    out = []
    for i in range(n):
        t = i / SR
        a = 1.0 if attack <= 0 else min(1.0, t / attack)
        d = math.exp(-t / decay) if decay > 0 else 1.0
        out.append(a * d)
    return out


def mix_into(dst, src, at=0, gain=1.0):
    for i, s in enumerate(src):
        j = at + i
        if 0 <= j < len(dst):
            dst[j] += s * gain


def sine(n, freq, decay, phase=0.0):
    out = []
    for i in range(n):
        t = i / SR
        out.append(math.sin(2 * math.pi * freq * t + phase) * math.exp(-t / decay))
    return out


def gunshot(rng, body=140, crack=1800, dur=0.85, punch=1.0, tail=0.35):
    n = int(SR * dur)
    buf = [0.0] * n
    crack_n = int(SR * 0.045)
    c = highpass(noise(crack_n, rng), 0.35)
    e = env(crack_n, 0.0004, 0.012)
    mix_into(buf, [a * b for a, b in zip(c, e)], 0, 0.9 * punch)
    body_n = int(SR * 0.12)
    b = sine(body_n, body, 0.045)
    b2 = sine(body_n, body * 0.5, 0.07)
    mix_into(buf, [x + y for x, y in zip(b, b2)], 0, 0.8 * punch)
    # mechanical click
    click = highpass(noise(int(SR * 0.008), rng), 0.6)
    mix_into(buf, [s * math.exp(-i / 40) for i, s in enumerate(click)], int(SR * 0.01), 0.25)
    # outdoor tail: filtered noise + a slapback
    tail_n = int(SR * tail)
    t = lowpass(noise(tail_n, rng), 0.08)
    te = env(tail_n, 0.01, tail * 0.45)
    mix_into(buf, [a * b for a, b in zip(t, te)], int(SR * 0.03), 0.45)
    mix_into(buf, [a * b * 0.4 for a, b in zip(t, te)], int(SR * 0.09), 0.3)
    return buf


def loop_wind(rng, seconds=6.0):
    n = int(SR * seconds)
    x = lowpass(noise(n, rng), 0.02)
    x = lowpass(x, 0.03)
    # slow amplitude
    out = []
    for i, s in enumerate(x):
        t = i / SR
        amp = 0.55 + 0.45 * math.sin(2 * math.pi * t / 3.7) * math.sin(2 * math.pi * t / 1.9)
        out.append(s * amp)
    # crossfade ends for looping
    fade = int(SR * 0.4)
    for i in range(fade):
        k = i / fade
        out[i] = out[i] * k + out[-fade + i] * (1 - k)
    return out


def loop_ocean(rng, seconds=6.0):
    n = int(SR * seconds)
    bed = lowpass(noise(n, rng), 0.015)
    out = bed[:]
    # occasional wash
    for k in range(5):
        start = int((0.4 + k * 1.1) * SR)
        wash_n = int(SR * 1.3)
        w = lowpass(noise(wash_n, rng), 0.05)
        e = env(wash_n, 0.25, 0.55)
        mix_into(out, [a * b for a, b in zip(w, e)], start, 0.7)
    fade = int(SR * 0.3)
    for i in range(fade):
        k = i / fade
        out[i] = out[i] * k + out[-fade + i] * (1 - k)
    return out


def loop_rain(rng, seconds=4.0):
    n = int(SR * seconds)
    x = highpass(noise(n, rng), 0.25)
    x = lowpass(x, 0.45)
    return x


def loop_engine(rng, rpm_hz=38, seconds=3.0, rasp=0.3):
    n = int(SR * seconds)
    out = []
    for i in range(n):
        t = i / SR
        pulse = abs(math.sin(2 * math.pi * rpm_hz * t)) ** 6
        low = math.sin(2 * math.pi * (rpm_hz * 0.5) * t)
        hiss = rng.uniform(-1, 1) * rasp
        out.append(pulse * 0.8 + low * 0.25 + hiss * 0.05)
    return lowpass(out, 0.2)


def loop_heli(rng, seconds=3.0):
    n = int(SR * seconds)
    out = []
    blade = 18.5  # blade-pass-ish
    for i in range(n):
        t = i / SR
        b = math.sin(2 * math.pi * blade * t)
        b += 0.4 * math.sin(2 * math.pi * blade * 2 * t)
        # doppler-less thump
        thump = (math.sin(2 * math.pi * (blade / 2) * t) > 0.92)
        hiss = rng.uniform(-1, 1)
        out.append(b * 0.55 + (0.4 if thump else 0) + hiss * 0.04)
    return lowpass(out, 0.18)


def foot(rng, brightness=0.4, dur=0.18):
    n = int(SR * dur)
    x = lowpass(noise(n, rng), brightness)
    e = env(n, 0.002, 0.045)
    body = sine(n, 90 + rng.uniform(-15, 15), 0.04)
    return [a * b + c * 0.5 for a, b, c in zip(x, e, body)]


def impact(rng, freq, dur=0.4, noise_amt=0.5):
    n = int(SR * dur)
    body = sine(n, freq, 0.06)
    crack = [a * b for a, b in zip(noise(int(SR * 0.05), rng), env(int(SR * 0.05), 0.0005, 0.02))]
    buf = [0.0] * n
    mix_into(buf, body, 0, 0.8)
    mix_into(buf, crack, 0, noise_amt)
    return buf


def ui_click(rng):
    n = int(SR * 0.06)
    return [math.sin(2 * math.pi * 1400 * i / SR) * math.exp(-i / 400) for i in range(n)]


def parachute(rng):
    n = int(SR * 1.2)
    x = lowpass(noise(n, rng), 0.08)
    e = [math.sin(math.pi * i / n) for i in range(n)]
    flap = [math.sin(2 * math.pi * 3 * i / SR) * 0.5 + 0.5 for i in range(n)]
    return [a * b * (0.4 + c) for a, b, c in zip(x, e, flap)]


def explode(rng):
    n = int(SR * 1.6)
    buf = [0.0] * n
    boom = sine(n, 48, 0.35)
    boom2 = sine(n, 90, 0.18)
    crack = noise(int(SR * 0.2), rng)
    crack = lowpass(crack, 0.2)
    mix_into(buf, boom, 0, 1.0)
    mix_into(buf, boom2, 0, 0.5)
    mix_into(buf, crack, 0, 0.7)
    debris = lowpass(noise(n, rng), 0.05)
    e = env(n, 0.01, 0.5)
    mix_into(buf, [a * b for a, b in zip(debris, e)], int(SR * 0.05), 0.4)
    return buf


def whistle(rng):
    n = int(SR * 0.35)
    out = []
    for i in range(n):
        t = i / n
        f = 1800 - 1200 * t
        out.append(math.sin(2 * math.pi * f * i / SR) * math.sin(math.pi * t) * 0.4)
        out[i] += rng.uniform(-1, 1) * 0.05 * math.sin(math.pi * t)
    return out


def heartbeat(rng):
    n = int(SR * 1.1)
    buf = [0.0] * n
    for at, gain in ((0.0, 1.0), (0.18, 0.65)):
        thump = sine(int(SR * 0.12), 55, 0.05)
        mix_into(buf, thump, int(at * SR), gain)
    return buf


def radio(rng):
    n = int(SR * 0.25)
    x = highpass(noise(n, rng), 0.4)
    e = env(n, 0.005, 0.08)
    return [a * b for a, b in zip(x, e)]


def reload_mech(rng, metal=1.0):
    n = int(SR * 0.45)
    buf = [0.0] * n
    for at, f, d in ((0.0, 900, 0.02), (0.08, 600, 0.03), (0.22, 1400, 0.015), (0.30, 500, 0.04)):
        click = sine(int(SR * 0.05), f, d)
        mix_into(buf, click, int(at * SR), metal)
        nz = noise(int(SR * 0.02), rng)
        mix_into(buf, nz, int(at * SR), 0.15 * metal)
    return buf


def main():
    rng = random.Random(7)
    guns = {
        "gun_mk4.wav": dict(body=155, crack=2100, dur=0.7, punch=1.0, tail=0.28),
        "gun_kr47.wav": dict(body=110, crack=1600, dur=0.85, punch=1.15, tail=0.4),
        "gun_vx9.wav": dict(body=180, crack=2400, dur=0.45, punch=0.7, tail=0.16),
        "gun_sable.wav": dict(body=130, crack=1900, dur=0.8, punch=1.05, tail=0.32),
        "gun_longline.wav": dict(body=80, crack=1400, dur=1.15, punch=1.3, tail=0.55),
        "gun_breach.wav": dict(body=90, crack=900, dur=0.7, punch=1.25, tail=0.22),
        "gun_saw.wav": dict(body=120, crack=1700, dur=0.55, punch=0.95, tail=0.25),
        "gun_pistol.wav": dict(body=170, crack=2200, dur=0.4, punch=0.65, tail=0.14),
        "gun_rocket.wav": dict(body=70, crack=800, dur=0.5, punch=0.8, tail=0.2),
        "gun_distant.wav": dict(body=90, crack=700, dur=1.1, punch=0.55, tail=0.6),
        "gun_suppressed.wav": dict(body=200, crack=500, dur=0.35, punch=0.35, tail=0.08),
    }
    for name, kw in guns.items():
        write_wav(name, gunshot(rng, **kw), 0.95)

    write_wav("explode.wav", explode(rng), 0.95)
    write_wav("whiz.wav", whistle(rng), 0.7)
    write_wav("heartbeat.wav", heartbeat(rng), 0.8)
    write_wav("radio.wav", radio(rng), 0.5)
    write_wav("reload.wav", reload_mech(rng), 0.8)
    write_wav("reload_bolt.wav", reload_mech(random.Random(3), 1.3), 0.85)
    write_wav("ui.wav", ui_click(rng), 0.6)
    write_wav("parachute.wav", parachute(rng), 0.7)
    write_wav("impact_dirt.wav", impact(rng, 80, 0.35, 0.7), 0.8)
    write_wav("impact_concrete.wav", impact(rng, 180, 0.3, 0.45), 0.8)
    write_wav("impact_metal.wav", impact(rng, 420, 0.45, 0.35), 0.75)
    write_wav("impact_wood.wav", impact(rng, 220, 0.3, 0.4), 0.75)
    write_wav("impact_flesh.wav", impact(rng, 140, 0.2, 0.25), 0.7)
    write_wav("impact_water.wav", impact(rng, 160, 0.5, 0.6), 0.8)
    write_wav("foot_dirt.wav", foot(rng, 0.25), 0.7)
    write_wav("foot_grass.wav", foot(random.Random(2), 0.18), 0.65)
    write_wav("foot_concrete.wav", foot(random.Random(4), 0.55), 0.75)
    write_wav("foot_metal.wav", foot(random.Random(5), 0.7), 0.7)
    write_wav("foot_water.wav", foot(random.Random(6), 0.3, 0.28), 0.7)
    write_wav("wind.wav", loop_wind(rng), 0.55)
    write_wav("ocean.wav", loop_ocean(rng), 0.6)
    write_wav("rain.wav", loop_rain(rng), 0.35)
    write_wav("engine.wav", loop_engine(rng, 36, 3.0, 0.25), 0.7)
    write_wav("engine_boat.wav", loop_engine(random.Random(8), 28, 3.0, 0.15), 0.65)
    write_wav("heli.wav", loop_heli(rng), 0.7)
    write_wav("plane.wav", loop_engine(random.Random(9), 48, 4.0, 0.45), 0.6)
    write_wav("zone.wav", sine(int(SR * 0.6), 440, 0.25), 0.4)
    write_wav("pin.wav", sine(int(SR * 0.15), 1800, 0.05), 0.5)
    write_wav("empty.wav", sine(int(SR * 0.05), 900, 0.02), 0.5)


if __name__ == "__main__":
    main()
