"""Rebuild the original Riptide competitors, gear, pickups, canopies and gulls."""
import argparse
import os
from pathlib import Path
import sys

sys.dont_write_bytecode = True
CACHE = Path(__file__).resolve().parents[2] / 'Saved' / 'Tests' / 'Suits'
CACHE.mkdir(exist_ok=True, parents=True)
os.environ['TMPDIR'] = str(CACHE)


def equipment(samples):
    from instruments import generate
    from grades import build
    from gear import worlds
    generate(samples)
    build(samples)
    worlds(samples)


def loop_device(samples):
    from loop import build
    build(publish=True, samples=samples)


def operator(samples):
    from gloves import build_gloves
    from overlays import overlays
    build_gloves(samples)
    overlays()


def lower(samples):
    from legs import build
    build(samples)


def ledge(samples):
    from ledge import build
    build(samples)


def runners(samples):
    from athletes import build
    from pressure import make_parts
    make_parts(min(56, samples))
    build(samples)


def riding(samples):
    from riders import build
    build(samples)


def loot(samples):
    from salvage import build
    build(min(48, samples))


def canopy(_samples):
    from parafoil import build
    build()


def birds(samples):
    from gulls import build
    build(samples)


def main():
    groups = {f.__name__: f for f in (equipment, loop_device, operator, lower, ledge, runners, riding, loot, canopy, birds)}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('groups', nargs='*', metavar='group', help=' | '.join(groups))
    parser.add_argument('--samples', type=int, default=64,
                        help='upper bound on baked occlusion samples per vertex')
    args = parser.parse_args()
    if args.samples < 0:
        parser.error('sample count must be nonnegative')
    if set(args.groups) - set(groups):
        parser.error('choose from ' + ', '.join(groups))
    for group in dict.fromkeys(args.groups) or groups:
        groups[group](args.samples)
    from verify import verify
    return 0 if verify() else 1


if __name__ == '__main__':
    raise SystemExit(main())
