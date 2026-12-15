#!/bin/bash
set -e
cd "$(dirname "$0")/Art"
for name in aerial_grass_rock coast_sand_05 sparse_grass rock_face_03 asphalt_02 gravel_road rough_plaster_03 pine_bark; do
 for channel in diff nor_dx; do
  file=${name}_${channel}_1k.jpg
  curl -LsSf --retry 2 -o "$file" "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/$name/$file" || echo "$file unavailable"
 done
done
curl -LsSf --retry 2 -o sky.hdr 'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/furry_clouds_4k.hdr'
curl -LsSf --retry 2 -o dusk.hdr 'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/evening_road_01_puresky_4k.hdr'
