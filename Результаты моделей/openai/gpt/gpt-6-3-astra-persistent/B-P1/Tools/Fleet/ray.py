"""Offline RAY generator. All exports stay staged until ray_check.py publishes them."""

import json
import os
import sys
from functools import partial
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from drydock import TMP
from ray_console import cabin, cell, lever
from ray_fans import fan, gain, lift, rudder
from ray_finish import weather
from ray_hull import build as hull
from ray_skirt import build as skirt
from ray_stage import DRIVE, apply, name_at, parts

BUILD = {
    "ray": hull,
    "ray_skirt": skirt,
    "ray_fan_l": partial(fan, side=-1),
    "ray_fan_r": partial(fan, side=1),
    "ray_lift": lift,
    "ray_rudder": rudder,
    "ray_gain": gain,
    "ray_lever": lever,
    "ray_cell": cell,
    "ray_cabin": cabin,
}


class Bake:
    """Short ambient ray probes in Blender's local BVH. No add-ons needed."""

    def __init__(self, mesh, samples, blockers=(), strength=0.683):
        self.samples = samples
        self.strength = strength
        if not samples:
            return
        from mathutils.bvhtree import BVHTree
        xyz = [np.asarray(mesh.v, dtype=float)[:, :3]]
        tris = [np.asarray(mesh.f, dtype=int)]
        offset = len(xyz[0])
        for extra, frame in blockers:
            xyz.append(apply(frame, np.asarray(extra.v, dtype=float)[:, :3]))
            tris.append(np.asarray(extra.f, dtype=int) + offset)
            offset += len(extra.v)
        self.tree = BVHTree.FromPolygons(np.vstack(xyz).tolist(), np.vstack(tris).tolist(), all_triangles=True)

    def __call__(self, a):
        if not self.samples:
            return
        samples = self.samples
        i = np.arange(samples, dtype="f") + 0.5
        rr = np.sqrt(i / samples)
        angle = i * 2.39996323
        offsets = np.stack([rr*np.cos(angle), rr*np.sin(angle), np.sqrt(1-i/samples)], axis=1)
        # Repeated UV seams with coincident normals can use a single probe.
        keys, inv = np.unique(a[:, :6], axis=0, return_inverse=True)
        normals = keys[:, 3:6]
        xyz = keys[:, :3]
        v = np.cross(normals, np.where(abs(normals[:, 0:1]) < 0.90, (1, 0, 0), (0, 1, 0)))
        v /= np.linalg.norm(v, axis=1, keepdims=True)
        basis = np.stack((np.cross(v, normals), v, normals), axis=1)
        occ = np.zeros(len(keys), dtype="f")
        probe = self.tree.ray_cast
        for start in range(0, len(keys), 800):
            seg = slice(start, start+800)
            sites = (xyz[seg] + normals[seg] * 0.0026).tolist()
            directions = (offsets @ basis[seg]).tolist()
            distances = np.asarray([
                [(probe(point, ray, 1.77)[3] or 10.0) for ray in rays]
                for point, rays in zip(sites, directions)
            ], dtype="f")
            occ[seg] = np.mean(0.52*np.exp(-distances*3.1) + 0.48*np.exp(-distances*18.5), axis=1)
        a[:, 12:] *= 1.0 - self.strength * occ[inv.reshape(-1), None] * (a[:, 10:11] < 0.1)


def stage(asset, level, mesh, samples, finish, blockers=(), strength=0.683):
    bake = Bake(mesh, samples, blockers, strength)
    def grade(a):
        bake(a)
        finish(a)
    return mesh.save("fleet_" + name_at(asset, level), ao=0, preview=True, grade=grade)


def assembly(assets, samples, top):
    frames = dict(parts(cockpit=True))
    for level in range(1 if top else 4):
        models = {}
        def get(name):
            if name not in models:
                models[name] = BUILD[name](level)
            return models[name]
        for name in assets:
            if level > DRIVE[name]:
                continue
            mesh = get(name)
            n = 0 if name in ("ray_cell", "ray_gain") else samples
            shades = []
            if n and level <= 1:
                if name == "ray":
                    shades.append((get("ray_skirt"), np.eye(4)))
                elif name in ("ray_fan_l", "ray_fan_r", "ray_lift", "ray_rudder", "ray_skirt", "ray_cabin"):
                    shades.append((get("ray"), np.linalg.inv(frames[name])))
            stage(name, level, mesh, n, partial(weather, part=name), shades)


def run(argv):
    count = int(argv[0]) if argv and argv[0].isdigit() else 64
    names = [name for name in BUILD if name in argv]
    wreck = "scar" in argv
    top = "top" in argv
    if names or not wreck:
        assembly(names or tuple(BUILD), count, top)
    if wreck or "all" in argv:
        from ray_scar import export
        record = export(stage, count)
        dest = TMP / "fleet_ray.json"
        scratch = dest.with_suffix(".partial")
        scratch.write_text(json.dumps({"fleet_ray_scar": record}, sort_keys=True, separators=(",", ":"))+"\n")
        os.replace(scratch, dest)


if __name__ == "__main__":
    run(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:])
