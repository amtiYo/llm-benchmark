"""Publish original grounded hulls and corresponding airborne fragments."""

import importlib
import json
import os
import sys
from functools import partial

import numpy as np
from drydock import ART, TMP
from scar_detail import centroid, collapse, fire_damage

DEBRIS = {"dart": ("fork", "pack"), "rover": ("tire", "door"), "vtol": ("ring", "blade"), "boat": ("hatch", "foil")}
KEY = "fleet_scar_"


def point(q):
    return [round(float(c), 5) for c in q]


def bounds(vertices):
    return point(vertices[:, :3].min(0)), point(vertices[:, :3].max(0))


def publish(asset, mesh, ao, preview, level, anchor=None):
    if anchor is not None:
        mesh.offset(-np.asarray(anchor))
    elif min(v[2] for v in mesh.v) < 0.0:
        mesh.distort(lambda x, y, z: (x, y, collapse(z, 0.047)))
    if anchor is None:
        dz = min(v[2] for v in mesh.v)
        if abs(dz) > 0.101:
            raise ValueError((asset, level, "poor seating", dz))
        mesh.offset((0.0, 0.0, -dz))
        if level == 0:
            mesh.surface_wear({"rover": 756, "vtol": 578, "boat": 819, "dart": 417}[asset], 6235 + len(mesh.zones))
    name = KEY + asset + (f"_lod{level}" if level else "")
    assert mesh.zones
    return mesh.save(
        name,
        ao=ao,
        ao_strength=0.644,
        preview=preview,
        grade=partial(
            fire_damage,
            zones=mesh.zones,
            part=anchor is not None,
            drop=anchor if anchor is not None else (0.0, 0.0, 0.0),
        ),
    )


def build(kind, ao, preview):
    family = importlib.import_module("scar_" + kind)
    record = {}
    for i in range(4):
        body = family.body(i)
        v, _ = publish(kind, body, ao, preview, i)
        if i == 0:
            lo, hi = bounds(v)
            record = {
                "size": point(np.subtract(hi, lo)),
                "bounds": [lo, hi],
                "boxes": body.manifest["boxes"],
                "waterline": body.waterline,
                "heat": point(body.zones[0][0]),
                "debris": [],
            }
    for piece in DEBRIS[kind]:
        center = None
        radius = 0.0
        for i in range(3):
            part = getattr(family, piece)(i)
            if center is None:
                center = point(centroid(np.asarray(part.v), np.asarray(part.f)))
            v, _ = publish(piece, part, ao, preview, i, center)
            radius = max(radius, float(np.linalg.norm(v[:, :3], axis=1).max()))
            if i == 0:
                rest = round(-float(v[:, 2].min()), 5)
        record["debris"].append(
            {"mesh": KEY + piece, "origin": center, "radius": round(radius + 0.00001, 5), "rest": rest}
        )
    return record


def export(args):
    preview = "preview" in args
    target = (TMP if preview else ART) / "fleet_scar.json"
    selected = [kind for kind in DEBRIS if kind in args]
    data = {}
    if selected and target.exists():
        data = json.loads(target.read_text())
    ao = int(args[0]) if args and args[0].isdigit() else 56
    for kind in selected or DEBRIS:
        data[KEY + kind] = build(kind, ao, preview)
    tmp = target.with_suffix(".partial")
    tmp.write_text(json.dumps(data, separators=(",", ":"), sort_keys=True) + "\n")
    os.replace(tmp, target)


if __name__ == "__main__":
    export(sys.argv[1:])
