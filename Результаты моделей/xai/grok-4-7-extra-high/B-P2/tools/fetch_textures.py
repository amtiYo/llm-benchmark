#!/usr/bin/env python3
"""Download a small CC0 PBR set from Poly Haven (1K JPEG)."""
import json
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "AshenCoast" / "Content" / "Raw" / "Textures"
OUT.mkdir(parents=True, exist_ok=True)

# Logical name -> polyhaven asset. Maps we care about.
ASSETS = {
    "grass": "grass_ground",
    "sand": "coast_sand_01",
    "rock": "rock_face",
    "mud": "brown_mud_02",
    "snow": "snow_02",
    "asphalt": "asphalt_02",
    "forest": "brown_mud_leaves_01",
    "gravel": "rocks_ground_01",
    "concrete": "concrete_wall_008",
    "plaster": "rough_plaster_03",
    "roof": "corrugated_iron",
    "wood": "wood_planks",
    "metal": "metal_plate",
    "rust": "rusty_metal_02",
    "fabric": "denim_fabric",
    "bark": "bark_brown_02",
    "paint": "blue_metal_plate",
    "rubber": "rubber_tiles",
    "brick": "brick_wall_02",
    "cliff": "aerial_rocks_02",
}

MAPS = ("diff", "nor_gl", "rough")


def main():
    ok = 0
    opener = urllib.request.build_opener()
    opener.addheaders = [("User-Agent", "Mozilla/5.0 AshenCoast/1.0")]
    urllib.request.install_opener(opener)
    for logical, asset in ASSETS.items():
        for map_name in MAPS:
            dest = OUT / f"{logical}_{map_name}.jpg"
            if dest.exists() and dest.stat().st_size > 1000:
                ok += 1
                continue
            url = (
                "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/"
                f"{asset}/{asset}_{map_name}_1k.jpg"
            )
            try:
                urllib.request.urlretrieve(url, dest)
                print("got", dest.name, dest.stat().st_size)
                ok += 1
            except Exception as e:
                print("download fail", logical, map_name, e)
    print("done", ok)


if __name__ == "__main__":
    main()
