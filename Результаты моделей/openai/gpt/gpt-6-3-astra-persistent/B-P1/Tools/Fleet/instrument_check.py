"""Binary, sightline, gauge and C++ rig verification for the first-person dashboards."""

from collections import Counter
from dataclasses import astuple
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from check import ART, DIALS, SCRATCH, gauge_check, mesh, ray_distance, rotor_check, sight_check, source, wheel_check
import instrument_stage as rig

# Guard the five deliberately replaced pilot meshes against accidental edits.
# New additions must be absent or already identical to the validated source.
ORIGINAL = {
    "rover_cabin": "736b06197dae36caca93a336d62c9beb7beb3960f0e0eceddb338650ad026609",
    "rover_yoke": "a3f45289199291b250aae00f20045881a54f727f452430a90ee0a539440f1b69",
    "boat_cabin": "ba2b0e4c154d845083c8cece8c074625b667dee507bea20aba23884ba1b0e0b2",
    "boat_yoke": "53ff92a912a728dfb4cade4d6a6f21cad9dee30e163ef1a6620661afced53e63",
    "vtol_cabin": "4c45bfca6b3a335b336b92eef84ef758e6d41647d62289064051a28b1f3a2b20",
}


def parity(trim=False):
    from trim_stage import parts as trim_parts
    root = Path(__file__).resolve().parents[2]
    reference = root / "Tools" / "Suits" / "tests"
    examples, expected = [], []
    samples = 97 if trim else 48
    for k in range(3):
        slots = None
        for i in range(samples):
            scale = i/(samples-1)
            speed = 104.*np.sin(i*1.217) if trim else i**2*0.16-21.34
            state = rig.State(k, 1.07*np.sin(1.71*i), -1.05*np.cos(1.211*i), speed,
                              1.03-1.153*scale, 1.16*scale-0.085, 23.8*np.sin(i*1.52), 66.*np.cos(i*0.39),
                              31.*np.cos(i*0.57), 1128*scale-12., i%2, i*35.39-181.)
            ranges = (0., 64., 86., 86.5, 91., 97., 102.2, 108.7, 109.999, 110., 2120.)
            range_sq = ranges[i % len(ranges)]**2
            row = astuple(state) + ((range_sq,) if trim else ())
            examples.append(" ".join(str(x) for x in row))
            if not trim:
                expected.extend((("eye", rig.matrix(rig.EYES[k])),
                                 ("grip_l", rig.grip(state, -1)), ("grip_r", rig.grip(state, 1)),
                                 ("pedal_l", rig.pedal(k, -1)), ("pedal_r", rig.pedal(k, 1))))
            emitted = list(trim_parts(state, range_sq) if trim else rig.parts(state))
            if trim and range_sq >= 110.**2:
                assert not emitted
                continue
            count = Counter(name for name, pose in emitted)
            assert slots in (None, count), (k, i, slots, count)
            slots = count
            expected.extend(("fleet_"+name, pose) for name, pose in emitted)
    with tempfile.TemporaryDirectory(dir=SCRATCH) as path:
        tmp = Path(path)
        (tmp/"CoreMinimal.h").write_text('#pragma once\n#define RIPTIDE_POSE_VEHICLES\n#include "PoseMath.hpp"\n')
        tool = tmp/"instrument_pose_check"
        cc = ["clang++", "-std=c++20", "-Wall", "-Wextra", "-Werror", "-Wshadow",
              "-I", tmp, "-I", reference, "-I", root/"Source"/"Riptide",
              Path(__file__).with_name("instrument_pose_check.cpp"), "-o", tool]
        subprocess.run(cc, check=True, env={**os.environ, "TMPDIR":path})
        cmd = [tool, "--trim"] if trim else [tool]
        result = subprocess.run(cmd, check=True, input="\n".join(examples), capture_output=True, text=True)
    for (want, pose), line in zip(expected, result.stdout.splitlines(), strict=True):
        name, *coords = line.split()
        m = np.array(coords, dtype=float).reshape((4, 3)).T
        assert name == want and np.max(np.abs(m - pose[:3])) < 1e-10, (want, name, pose, m)
    print(f"C++ rig matches all {len(expected):,} matrices across {len(examples)} driver states.")


def instruments():
    for k, name in enumerate(rig.NAMES):
        state = rig.State(k)
        active = list(rig.parts(state))
        stats = Counter(n for n, m in active)
        total = sum(len(mesh(n)[1])*copies for n, copies in stats.items())
        assert total < (30500, 37300, 45900)[k], (k, total)
        print(f"{name} cockpit {total:,} triangles in {len(stats)} batches and {len(active)} instances")
        DIALS[name+"_cabin"] = rig.DIAL[k]
        # Check the heading against the world frame. North is nominal +X and
        # each cardinal point arrives under the fore-and-aft index in turn.
        if k:
            for a in range(-360, 361, 5):
                north = rig.frame(turn=-a)
                disk = dict(rig.parts(rig.State(k, heading=a)))["panel_heading"]
                assert np.max(np.abs(disk @ north - rig.compass(k))) < 1e-10
    attitude()
    gauge_check()
    wheel_check()
    rotor_check()
    sight_check()


def attitude():
    # Compare the air/sea split with a world-level horizon. The driver
    # observes the back hemisphere, so forward reverses at the display.
    deck = np.linalg.inv(rig.centre(2))
    count = 0
    for pitch in range(-36, 37, 6):
        for roll in range(-72, 73, 6):
            st = rig.State(2, pitch=pitch, roll=roll, heading=151.)
            body = rig.frame(tilt=pitch, bank=roll, turn=st.heading)
            models = dict(rig.parts(st))
            sphere = deck @ models["panel_horizon"]
            needle = deck @ models["panel_bank"]
            up = body[2, :3]*[-1., 1., 1.]
            assert np.allclose(sphere[:3, 2], up), (pitch, roll)
            # The bank marker keeps a fixed radius even under a steep climb.
            vertical = up[1:] / np.linalg.norm(up[1:])
            assert np.allclose(needle[1:3, 2], vertical), (pitch, roll)
            count += 1
    print(f"Pitch, bank and world horizon agree in {count} flight attitudes.")


def field():
    for k, name in enumerate(rig.NAMES):
        eye = np.array(rig.EYES[k])
        triangles = []
        for n, pose in rig.parts(rig.State(k, 1., 1., 42., 0.41, 0.35, 18., 36., 9., 124., True, -63.)):
            v, f = mesh(n)
            triangles.append(rig.apply(pose, v)[f])
        tri = np.concatenate(triangles)
        first = 90.
        for yaw in range(-9, 10):
            rays = (tri-eye) @ rig.yaw(yaw)
            rays = rays[(rays[:, :, 1].min(1) <= 0.) & (rays[:, :, 1].max(1) >= 0.)]
            for tilt in np.arange(0., -48., -0.25):
                d = rig.pitch(tilt)[:, 0]
                depth = ray_distance(rays, np.zeros(3), d)
                if np.isfinite(depth):
                    first = min(first, -tilt)
                    break
        assert first > (23. if k == 2 else 13.), (name, first)
        print(f"{name} central ±9° cone clear to {first-.25:g}° down in quarter-degree samples")
        # With unzoomed landscape lenses, the complete numerical readouts
        # stay inside the frame at both ends of the requested pitch range.
        from math import radians, tan
        data = np.array([m[:3, 3] for n, m in rig.parts(rig.State(k, speed=51., altitude=144.))
                         if n in (rig.ICE_CELL, rig.HOT_CELL)])
        for tilt, aspect in ((-8., 16/9), (-13., 16/9), (-8., 16/10), (-13., 16/10)):
            local = (data-eye) @ rig.pitch(tilt)
            up = tan(radians((94., 99., 101.)[k]*0.5))
            u, v = local[:, 1]/(up*local[:, 0]), aspect*local[:, 2]/(up*local[:, 0])
            assert max(abs(u).max(), abs(v).max()) <= 1., (name, tilt, aspect, u.min(), u.max(), v.min(), v.max())


def publish(trim=False):
    if "--preview" not in sys.argv or "--duplicates" not in sys.argv:
        raise ValueError("Publish requires the full staged verification")
    if trim:
        import trim_stage
        names = [trim_stage.asset(n, i) for n in trim_stage.RIG for i in range(3)]
    else:
        names = rig.RIG
    wanted = {name: "fleet_"+name+".rip" for name in names}
    for key, filename in wanted.items():
        incoming, dest = SCRATCH/filename, ART/filename
        assert incoming.is_file()
        if dest.exists() and dest.read_bytes() != incoming.read_bytes():
            if hashlib.sha256(dest.read_bytes()).hexdigest() != ORIGINAL.get(key):
                raise FileExistsError(dest)
    script = "trim.sh" if trim else "instruments.sh"
    subprocess.run([Path(__file__).with_name(script), "clearance", "--preview"], check=True)
    for filename in wanted.values():
        incoming, dest = SCRATCH/filename, ART/filename
        if not dest.exists() or dest.read_bytes() != incoming.read_bytes():
            temporary = dest.with_suffix(".partial")
            temporary.write_bytes(incoming.read_bytes())
            os.replace(temporary, dest)
    assert all((ART/name).read_bytes() == (SCRATCH/name).read_bytes() for name in wanted.values())
    print(f"Published {len(wanted)} files. No changes outside the selected set.")


def main():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    parity()
    amount = 0
    for name in rig.RIG:
        v, f = mesh(name)
        amount += source(name+".rip").stat().st_size
        print(f"{name:24s} {len(f):7,d} triangles {len(v):8,d} vertices")
    print(f"Total {amount:,} bytes")
    instruments()
    field()
    if "--publish" in sys.argv:
        publish()


if __name__ == "__main__":
    main()
