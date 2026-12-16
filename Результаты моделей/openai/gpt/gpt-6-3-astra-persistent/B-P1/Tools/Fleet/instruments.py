"""Stage the original three rides' articulated first-person assemblies in Saved/Tests/Fleet."""

import importlib.util
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import jackal
import kite
import instrument_art as detail
from instrument_stage import RIG
from ray import Bake

# Blender already owns the "manta" module name for its fluid solver.
spec = importlib.util.spec_from_file_location("riptide_boat", Path(__file__).with_name("manta.py"))
manta = importlib.util.module_from_spec(spec)
spec.loader.exec_module(manta)


def models():
    return {
        "rover_cabin": lambda: jackal.rover(0, True),
        "rover_yoke": jackal.yoke,
        "boat_cabin": lambda: manta.boat(0, True),
        "boat_yoke": manta.helm,
        "vtol_cabin": lambda: kite.vtol(0, True),
        "panel_stick_l": lambda: detail.stick(-1),
        "panel_stick_r": lambda: detail.stick(1),
        "panel_horizon": detail.globe,
        "panel_bank": detail.bank_bug,
        "panel_amber": detail.amber_cell,
        "panel_trim": detail.trim,
        "panel_heading": detail.heading_card,
    }


def export(name, d, samples):
    size = 0 if name in ("panel_horizon", "panel_bank", "panel_amber") else samples
    bake = Bake(d, size, strength=0.687)
    def grade(a):
        bake(a)
        if name == "rover_cabin":
            jackal.patina(a)
        if name == "boat_cabin":
            manta.patina(a)
        x, y, z = a[:, :3].T
        painted = ((a[:, 11] == 4.) | (a[:, 11] == 0.)) & (a[:, 10] < 0.01)
        grain = 0.013*np.sin(29.*x + 23.45*y - 17.3*z) + 0.014*np.cos(61.3*x - 92.*y + 113.18*z)
        a[:, 12:] *= 1.0 + (painted * grain)[:, None]
    d.save("fleet_"+name, ao=0, grade=grade, preview=True)


def run(argv):
    models_by_name = models()
    assert set(models_by_name) == set(RIG)
    samples = int(argv[0]) if argv else 72
    for name in argv[1:] or RIG:
        export(name, models_by_name[name](), samples)


if __name__ == "__main__":
    run(sys.argv[sys.argv.index("--")+1:])
