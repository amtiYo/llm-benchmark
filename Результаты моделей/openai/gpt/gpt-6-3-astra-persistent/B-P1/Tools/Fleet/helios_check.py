"""Validate HELIOS, optionally promoting complete staged files to Content/Forge."""

from collections import Counter
import hashlib
from itertools import pairwise
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

from check import ROOT, ART, SCRATCH, mesh
import helios_layout as ship
import helios_nav
import helios_stage as stage
from helios_clearance import verify


def parity():
    expected, commands = [],[]
    times = (0.,0.041,0.271,0.911,1.016,1.73,2.19,7.36,14.07,29.411,364.011,811.81)
    ranges = (0.,50.,80.,83.,95.,99.999,100.,260.,272.,323.,329.999,330.,
              625.,671.,711.,749.999,750.,815.,919.999,920.,1120.)
    for t in times:
        for r in ranges:
            q = r*r
            commands.append(f"{t:.17g} {q:.17g}")
            motions = list(stage.parts(t,q))
            slots = Counter(k for k,m in motions)
            assert all(slots[k] == 1 for k in stage.STATIC)
            for k, count, limit in (("helios_radar",2,920.),("helios_flash",3,750.),
                                    ("helios_guide",5,330.),("helios_echo",1,100.)):
                assert slots[k] == (count if r < limit else 0)
            for name, pose in motions:
                assert np.isfinite(pose).all() and np.linalg.det(pose[:3,:3]) > 0.
                expected.append(("fleet_"+name, pose))
    # No Unreal process. The C++ header uses just the vector and angle
    # operations also exercised by the local suits and instrument tests.
    with tempfile.TemporaryDirectory(dir=SCRATCH) as path:
        temp = Path(path)
        (temp/"CoreMinimal.h").write_text('#pragma once\n#define RIPTIDE_POSE_VEHICLES\n#include "PoseMath.hpp"\n')
        check = temp/"helios_pose_check"
        cmd = ["clang++","-std=c++20","-Wall","-Wextra","-Wshadow","-Werror",
               "-I", temp, "-I", ROOT/"Tools"/"Suits"/"tests", "-I", ROOT/"Source"/"Riptide",
               Path(__file__).with_name("helios_pose_check.cpp"), "-o", check]
        subprocess.run(cmd, check=True, env={**os.environ,"TMPDIR":path})
        result = subprocess.run([check], check=True, text=True, input="\n".join(commands),
                                capture_output=True)
    for (name, pose), line in zip(expected,result.stdout.splitlines(),strict=True):
        label, *values = line.split()
        actual = np.asarray(values,float).reshape((4,3)).T
        assert name == label and abs(actual-pose[:3]).max() < 1.e-10, (name,label,pose,actual)
    print(f"HELIOS C++ agrees with the inspected ship rig in {len(expected):,} matrices, "
          f"{len(commands)} times and distances.")


def assets():
    return [stage.asset(k,i) for k,n in stage.DETAIL.items() for i in range(n+1)]


def files():
    return ["fleet_"+key+".rip" for key in assets()] + ["fleet_helios.json"]


def geometry(level, distance, t=7.17):
    vv, ff, offset = [], [], 0
    for name, m in stage.parts(t,distance**2):
        v, f = mesh(stage.asset(name, level))
        vv.append(stage.apply(m, v))
        ff.append(f+offset)
        offset += len(v)
    return np.concatenate(vv), np.concatenate(ff)


def validate(preview):
    record = helios_nav.read(preview)
    spec = json.loads(json.dumps(ship.manifest()))["fleet_helios"]
    assert spec == record, "layout and staged manifest differ"
    base = SCRATCH if preview else ART
    paths = [base/path for path in files()]
    assert len(set(paths)) == len(paths) == 28
    assert all(f.is_file() for f in paths), [f for f in paths if not f.exists()]
    total = sum(f.stat().st_size for f in paths)
    signature = hashlib.sha256()
    for path in paths:
        signature.update(path.read_bytes())
    print(f"{len(paths)-1} HELIOS meshes and one manifest, {total:,} bytes. "
          f"Assembly SHA-256 {signature.hexdigest()}")
    for key, n in stage.DETAIL.items():
        stats = [mesh(stage.asset(key,i)) for i in range(n+1)]
        numbers = [len(f) for v,f in stats]
        assert all(a > b for a,b in pairwise(numbers)), key
        assert max(len(v) for v,f in stats) < 65536, key
    scales = Counter(name for name, m in stage.parts(0.))
    assert len(scales) == 9 and sum(scales.values()) == 16
    for level, distance in ((0,0.),(1,151.),(2,341.),(3,672.)):
        v,f = geometry(level,distance)
        assert len(f) < [145000,40000,12000,3600][level]
        assert (v.min(axis=0) >= np.array(record["bounds"][0])-1.e-4).all()
        assert (v.max(axis=0) <= np.array(record["bounds"][1])+1.e-4).all()
        print(f"LOD{level} with the {distance:g} m motion set, {len(f):,} triangles in "
              f"{len(set(name for name,m in stage.parts(0.,distance**2)))} distinct meshes.")
    # Compare the fixed assembly as a whole. A forward light belongs to
    # the equipment section, while the foredeck under it is on the hull.
    def envelope(level):
        fixed = np.concatenate([mesh(stage.asset(k,level))[0] for k in stage.STATIC])
        return np.stack((fixed.min(axis=0),fixed.max(axis=0)))
    bounds = envelope(0)
    for level in range(1,4):
        assert abs(bounds-envelope(level)).max() < 0.11, (level, bounds, envelope(level))
    for site in ship.MAST_LIGHTS:
        v = mesh("helios_flash")[0] + np.asarray(site)
        assert (v.max(axis=0) <= np.array(record["bounds"][1])).all()
    return record


def projected_cost():
    """Approximate mixed detail in a 90° 16:10 frame, before occlusion."""
    data = {}
    for name in stage.DETAIL:
        v = mesh(name)[0]
        center = 0.5*(v.max(axis=0)+v.min(axis=0))
        radius = np.linalg.norm(v-center, axis=1).max()
        data[name] = center, radius, [len(mesh(stage.asset(name,i))[1]) for i in range(4)]
    for distance in (60.,150.,300.,600.,1000.,1500.):
        triangles = []
        for angle in np.linspace(0.,np.pi*2.,12,endpoint=False):
            point = distance*np.array([np.cos(angle),np.sin(angle),0.])
            count = 0
            for name,m in stage.parts(3.12,distance**2):
                center, radius, detail = data[name]
                position = m[:3,:3]@center+m[:3,3]
                r = radius*np.linalg.norm(m[:3,0])
                coverage = 1.6*r/max(1.,np.linalg.norm(point-position))
                lod = sum(coverage < size for size in (0.19,0.066,0.022))
                count += detail[lod]
            triangles.append(count)
        print(f"At {distance:4g} m, estimated {min(triangles):,}–{max(triangles):,} triangles.")


def continuity():
    """Compare submerged-clipped orthographic silhouettes at three transitions."""
    from silhouettes import mask
    views = [(yaw,pitch) for pitch in (1,24,53) for yaw in range(0,181,30)] + [(0,86)]
    for level, reference in enumerate((154.,340.,665.), start=1):
        a,b = [geometry(n,reference) for n in (level-1,level)]
        def clip(v,f):
            f = f[v[f,2].max(axis=1)>0.]
            v[:,2] = np.maximum(0.,v[:,2])
            return v,f
        models = [clip(*item) for item in (a,b)]
        scale = 720./reference
        side = int(scale*115.)+16
        ss = (3,5,8)[level-1]
        scores = []
        for view in views:
            old,new = [mask(v,f,view,side,scale,np.array([0.,0.,13.]),ss) for v,f in models]
            scores.append((new.sum()/old.sum()-1.,np.abs(new-old).sum()/old.sum()))
        area, delta = np.asarray(scores).T
        worst = abs(area).argmax()
        print(f"LOD{level} over {len(views)} angles, mean silhouette change {delta.mean():.2%}, "
              f"largest projected area shift {area[worst]:+.2%} from {views[worst]}.",flush=True)
        assert max(abs(area)) < 0.074 and delta.mean() < 0.071, (level, delta.mean())


def publish():
    assert "--preview" in sys.argv and "--duplicates" in sys.argv
    subprocess.run([Path(__file__).with_name("helios.sh"), "contacts", "--preview"], check=True)
    # The complete manifest follows the meshes. No staged preview can
    # alter another production set in the fleet.
    for name in files():
        assert name.startswith("fleet_helios")
        dest = ART/name
        buf = (SCRATCH/name).read_bytes()
        if dest.exists() and dest.read_bytes() == buf:
            continue
        pending = dest.with_suffix(".partial")
        pending.write_bytes(buf)
        pending.replace(dest)
        assert dest.read_bytes() == buf
    print("Published and read back 27 HELIOS meshes and the validated manifest.")


def main():
    SCRATCH.mkdir(parents=True, exist_ok=True)
    preview = "--preview" in sys.argv
    record = validate(preview)
    parity()
    projected_cost()
    helios_nav.check(record)
    verify(record)
    continuity()
    if "--publish" in sys.argv:
        publish()


if __name__ == "__main__":
    main()
