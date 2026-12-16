"""Validate RAY artwork and kinematics directly from RIP1 files, off-engine."""

import json
import os
import struct
import subprocess
import sys
import tempfile
from itertools import pairwise
from pathlib import Path

import numpy as np
from check import ART, SCRATCH, clip_z, intersects_disk, mesh, ray_distance, source
from ray_stage import (
    DETAILS, DISPLAY, EYE, FAN, HIPS, LIFT, RUDDER, WRECK, apply, grip, matrix, mirror, mount, name_at,
    parts, pedal, pitch, yaw,
)
from scar_check import cover, survey
from scar_detail import centroid


def parity():
    """Run the same C++ pose code that draws RAY against the offline poses."""
    root = Path(__file__).resolve().parents[2]
    reference = root / "Tools" / "Suits" / "tests"
    examples = []
    expected = []
    for i in range(72):
        state = (1.25*np.sin(i*1.6), 1.07*np.cos(i*0.422), i*176.98, 1.15*np.sin(i*0.641),
                 1.672*i-41.14, 1.0-i*0.0146, i % 2, i//3 % 2)
        examples.append(" ".join(str(x) for x in state))
        steer, thrust, spin, lift, speed, charge, cockpit, boost = state
        expected.extend((
            ("mount", mount(lift)), ("eye", matrix(EYE)), ("hip", matrix(HIPS, pitch(3))),
            ("pedal_l", pedal(-1)), ("pedal_r", pedal(1)),
            ("grip_l", grip(-1, steer, thrust)), ("grip_r", grip(1, steer, thrust)),
        ))
        expected.extend(("fleet_" + name, pose) for name, pose in parts(*state))
    with tempfile.TemporaryDirectory(dir=SCRATCH) as path:
        temp = Path(path)
        stub = temp / "CoreMinimal.h"
        stub.write_text('#pragma once\n#define RIPTIDE_POSE_VEHICLES\n#include "PoseMath.hpp"\n')
        tool = temp / "ray_poses"
        cc = ["clang++", "-std=c++20", "-Wall", "-Wextra", "-Werror", "-Wshadow",
              "-I", temp, "-I", reference, "-I", root / "Source" / "Riptide",
              Path(__file__).with_name("ray_pose_check.cpp"), "-o", tool]
        subprocess.run(cc, check=True, env={**os.environ, "TMPDIR":path})
        result = subprocess.run([tool], check=True, input="\n".join(examples), capture_output=True, text=True)
    for (want, pose), line in zip(expected, result.stdout.splitlines(), strict=True):
        name, *coords = line.split()
        frame = np.array(coords, dtype=float).reshape((4, 3)).T
        assert name == want and np.max(np.abs(frame - pose[:3])) < 1e-10, (want, name, pose, frame)
    print(f"C++ and offline poses agree on all {len(expected):,} matrices in {len(examples)} states.")


def assembly(level=0, **state):
    points, faces = [], []
    frame = mount(state.get("lift", 0.0))
    for part, local in parts(**state):
        v, f = mesh(name_at(part, level))
        faces.append(f + sum(map(len, points)))
        points.append(apply(frame @ local, v))
    return np.concatenate(points), np.concatenate(faces)


def payload():
    sizes = 0
    count = 0
    for name, last in DETAILS.items():
        if "--live" in sys.argv and name in WRECK:
            continue
        levels = []
        for i in range(last + 1):
            asset = name_at(name, i)
            v, f = mesh(asset)
            data = source(asset + ".rip").read_bytes()
            n = struct.unpack_from("<I", data, 4)[0]
            raw = np.frombuffer(data, dtype=[("d", "<12f"), ("c", "u1", 4)], count=n, offset=12)
            if name in WRECK:
                assert np.all(raw["d"][:, 10] == 0.0), ("live lamp", asset)
            sizes += len(data)
            count += 1
            levels.append(len(f))
        assert all(x > y for x, y in pairwise(levels)), (name, levels)
        print(f"{name:16s}" + " ".join(f"{n:6d}" for n in levels))
    print(f"{count} meshes totaling {sizes:,} bytes")
    return sizes


def radial_cylinder(vertices, faces, radius, length, center, skip=0.0):
    """Triangles touching the swept fan volume. X is the axis."""
    tri = (vertices[faces] - center)[:, :, (1, 2, 0)]
    extent = np.array([radius, radius, length])
    near = tri[(tri.min(1) <= extent).all(1) & (tri.max(1) >= -extent).all(1)]
    for q in near:
        plane = clip_z(clip_z(list(q), length, -1), -length, 1)
        if not plane or np.linalg.norm(np.asarray(plane)[:, :2], axis=1).max() < skip:
            continue
        if intersects_disk(plane, radius):
            yield np.asarray(plane)


def mechanical():
    # Quarter speed gives a matching arc in every ring when fan phase wraps.
    for level in range(3):
        ring, _ = mesh(name_at("ray_gain", level))
        def spun(phase):
            return [apply(local, ring) for key, local in parts(boost=True, spin=phase) if key == "ray_gain"]
        for before, after in zip(spun(0), spun(360), strict=True):
            delta = np.linalg.norm(before[:, None, :] - after[None, :, :], axis=2)
            assert delta.min(axis=1).max() < 1e-5, ("gain ring wrap", level)
    clearance = []
    for level in range(4):
        v, f = mesh(name_at("ray", level))
        for s in (-1, 1):
            rotor, fs = mesh(name_at("ray_fan_l" if s < 0 else "ray_fan_r", level))
            radius = np.linalg.norm(rotor[:, 1:], axis=1)
            tips = rotor[radius > 0.153]
            length = abs(tips[:, 0]).max() + 0.003
            center = np.asarray(mirror(FAN, s))
            for margin in range(2, 22):
                pad = margin * 0.001
                hit = next(radial_cylinder(v, f, radius.max()+pad, length, center, 0.149), None)
                if hit is not None:
                    assert margin > 2, ("impeller contact", level, s, hit)
                    break
            clearance.append(margin - 1)
        # Steering surfaces and pitch channels can be at full deflection
        # simultaneously. The complete sweeps occupy separate X intervals.
        rudder, _ = mesh(name_at("ray_rudder", level))
        flap, _ = mesh(name_at("ray_lift", level))
        fore = max(apply(matrix(RUDDER, yaw(a)), rudder)[:, 0].max() for a in range(-31, 32))
        aft = min(apply(matrix(LIFT, pitch(a)), flap)[:, 0].min() for a in range(-30, 31))
        assert fore < aft - 0.028, ("vane collision", level, fore, aft)
        # The pitch shaft turns inside the bearing. Exclude the bearing
        # itself and check the extremities against the side of the shroud.
        for s in (-1, 1):
            for angle in range(-30, 31, 2):
                moved = apply(matrix(LIFT, pitch(angle)), flap)
                local = moved[moved[:, 1] * s > 0.0] - np.array(mirror(FAN, s))
                blade = local[np.linalg.norm(local[:, (0, 2)]+(0.284, 0), axis=1) > 0.048]
                assert np.linalg.norm(blade[:, 1:], axis=1).max() < 0.595
                assert blade[:, 0].max() < -0.197
    print(f"Both ducts pass the full fan sweeps at every LOD, minimum radial margin {min(clearance)} mm.")
    print("Full yaw and pitch sweeps remain in separate channels.")


def visibility():
    eyes = np.asarray(EYE)
    lowest = 90
    for steer, thrust in ((0, 0), (-1, 1), (1, -1), (-1, -1), (1, 1)):
        v, f = assembly(0, steer=steer, thrust=thrust, cockpit=True, speed=19.4, charge=0.64)
        tri = v[f]
        assert np.min(np.linalg.norm(v - eyes, axis=1)) > 0.277
        ahead = tri[tri[:, :, 0].max(1) > EYE[0]]
        for turn in (-36, -21, -9, 0, 9, 21, 36):
            # Reject points outside the current vertical section first.
            section = (ahead - eyes) @ yaw(turn)
            section = section[(section[:, :, 1].min(1) <= 0.0) & (section[:, :, 1].max(1) >= 0.0)]
            bottom = -1
            for tilt in range(0, -31, -1):
                hit = ray_distance(section, np.zeros(3), pitch(tilt)[:, 0])
                if np.isfinite(hit):
                    bottom = -tilt
                    break
            if bottom > 0:
                lowest = min(lowest, bottom)
                assert bottom >= (14 if abs(turn) <= 9 else 10), (steer, thrust, turn, bottom)
        # A speed reading, each analogue spindle and both live power bars
        # remain visible throughout steering and reverse thrust.
        for y, z in ((-0.259, 0), (0.259, 0), (0, 0.006), (-0.051, -0.078), (0.051, -0.078)):
            pos = apply(matrix(DISPLAY, pitch(-25)), np.array([0.0, y, z]))
            depth = ray_distance(ahead, eyes, pos - eyes)
            assert 0.961 < depth < 1.01, ("dial occlusion", steer, thrust, y, z, depth)
    print(f"Clear forward sightlines through at least {lowest-1} degrees down. Dashboard readable at full lock.")


def travel():
    min_reach, max_reach = 10.0, 0.0
    for s in (-1, 1):
        shoulder = np.asarray(HIPS) + pitch(3) @ (0.008, 0.213*s, 0.505)
        for turn in np.linspace(-1, 1, 17):
            for gas in np.linspace(-1, 1, 11):
                hold = grip(s, turn, gas)
                wrist = apply(hold, np.array((-0.08, 0.061*s, 0.0)))
                length = np.linalg.norm(wrist - shoulder)
                assert 0.40 < length < 0.651, (turn, gas, wrist, length)
                min_reach = min(min_reach, length)
                max_reach = max(max_reach, length)
    for level in range(4):
        for lift in np.linspace(-1, 1, 9):
            v, _ = assembly(level, lift=lift, steer=lift, thrust=-lift)
            assert abs(v[:, 2].min()) < 2e-6
            assert np.ptp(v[:, 0]) < 5.34 and np.ptp(v[:, 1]) < 3.28
    print(f"Seat-to-wrist reach {min_reach:.3f}–{max_reach:.3f} m. Ground contact maintained for all cushion heights.")


def wreck(levels):
    manifest = json.loads(source("ray.json").read_text())
    assert list(manifest) == ["fleet_ray_scar"]
    record = manifest["fleet_ray_scar"]
    shell = [mesh(name_at("ray_scar", level)) for level in range(4)]
    # Test with a partial draft on water, then check every dry cover box on land.
    assert record["waterline"] == 0.396
    for v, f in shell:
        above = (v[f, 2].min(axis=1) > record["waterline"]).mean()
        assert 0.12 < above < 0.93, ("wreck draft", above)
    dry = {**record, "waterline": 0.0}
    cover("ray", dry, shell)
    if "--fast" not in sys.argv:
        survey("ray_scar", shell)
    base, _ = levels[0]
    for part, name in zip(record["debris"], ("ray_impeller", "ray_fin"), strict=True):
        assert part["mesh"] == "fleet_" + name
        bits = [mesh(name_at(name, level)) for level in range(3)]
        v, f = bits[0]
        assert np.linalg.norm(centroid(v, f)) < 0.00002
        assert np.all((base.min(0) - 0.02 <= part["origin"]) & (part["origin"] <= base.max(0) + 0.02))
        delta = max(float(np.linalg.norm(q, axis=1).max()) for q, _ in bits) - part["radius"]
        assert abs(v[:, 2].min() + part["rest"]) < 0.00001
        assert -0.000025 <= delta <= 0.00001, (name, delta)
        assert len(f) < 2050 and len(bits[-1][1]) < 410
        if "--fast" not in sys.argv:
            survey(name, bits)


def publish():
    if "--preview" not in sys.argv or any(k in sys.argv for k in ("--live", "--fast")):
        raise ValueError("Publish requires all staged checks")
    names = ["fleet_" + name_at(name, level) + ".rip"
             for name, n in DETAILS.items() for level in range(n+1)]
    names.append("fleet_ray.json")
    assert set(names) == {p.name for p in SCRATCH.glob("fleet_ray*") if p.is_file()}
    for name in names:
        source_file, dest = SCRATCH / name, ART / name
        assert source_file.is_file()
        if dest.exists() and dest.read_bytes() != source_file.read_bytes():
            raise FileExistsError(dest)
    for name in names:
        dest = ART / name
        if dest.exists():
            continue
        tmp = dest.with_suffix(".partial")
        tmp.write_bytes((SCRATCH / name).read_bytes())
        os.replace(tmp, dest)
    assert all((ART / p).read_bytes() == (SCRATCH / p).read_bytes() for p in names)
    print(f"Published {len(names)} files.")


def check():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    parity()
    payload()
    levels = [assembly(i) for i in range(4)]
    amounts = [len(f) for v, f in levels]
    assert all(x < cap for x, cap in zip(amounts, (41400, 8100, 3400, 1050))), amounts
    v, f = levels[0]
    print("Neutral detail levels", amounts)
    print("Standing limits", v.min(0).round(3), v.max(0).round(3))
    mechanical()
    visibility()
    travel()
    if "--fast" not in sys.argv:
        survey("ray", levels)
    if "--live" not in sys.argv:
        wreck(levels)
    if "--publish" in sys.argv:
        publish()


if __name__ == "__main__":
    check()
