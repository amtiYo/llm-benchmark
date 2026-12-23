# Breakwater effects

These are original offline simulations and renders. The game uses only the nine transparent PNGs in Content/Models. Each atlas stores prelit sRGB color and straight alpha. The full set occupies 103.5 MiB as RGBA8 before mipmaps. The contact sheets in work/Fx*.jpg use a synthetic background to show how the effects composite.

## Playback

Tiles start in the top left. U increases right and V increases down. Read across each row and continue on the next. The two gun effects have four independent rows, with four successive frames in each row. Pivots use normalized coordinates inside a single tile.

|Atlas|Columns × rows|Tile side|Sequence|Pivot U, V|
|---|---|---|---|---|
|FxBlast|8 × 8|512 px|64 frames at 24 fps, once|0.50, 0.835|
|FxDust|8 × 4|256 px|32 frames at 24 fps, once|0.50, 0.749|
|FxFlame|8 × 4|256 px|32 frames at 24 fps, loop|0.50, 0.898|
|FxMuzzle|4 × 4|256 px|4 frames per row at 16–24 ms each|0.50, 0.50|
|FxJet|4 × 4|256 px|4 frames per row at 16–24 ms each|0.13, 0.50|
|FxSmoke|8 × 4|192 px|32 frames at 16 fps, loop|0.50, 0.90|
|FxSignal|8 × 4|192 px|32 frames at 16 fps, loop|0.50, 0.90|
|FxSplash|8 × 4|192 px|32 frames at 24 fps, once|0.50, 0.74|
|FxWake|8 × 4|128 px|32 frames at 24 fps, loop|0.50, 0.08|

- **Blast** opens on ignition and expands into a hot rolling column. Smoke and debris self-fade toward the last frames. Normal alpha blending preserves dark smoke. For added fire intensity, try multiplying the linear sample by `1 + 3 * smoothstep(.35, .9, sample.r)`. Horizontal mirroring works for repeated impacts.
- **Dust** includes earth fragments and a low pressure ring. **Splash** adds suspended water droplets and a ripple at the waterline.
- **Muzzle** faces the camera along the weapon axis. **Jet** is the same discharge in profile, traveling toward +U. Pick the same variant row in each. Show the first frame immediately to retain the brief hot peak. Columns 1–3 break up the flame and leave sparks and haze.
- **Flame** is sustained orange combustion. **Smoke** rises from a dark wreckage fire. **Signal** uses equal RGB values for tinting. Vary loop phase between multiple instances.
- **Wake** lies on the water. Align the transom to the pivot and point +V aft. Start around 4–6 hull widths across and 1.4 times that length.

The packer checks a clear alpha margin around each tile and extends nearby RGB into transparent pixels to support bilinear filtering. Keep filtering footprints inside the current tile at distant LODs.

## Authoring

`pyro.cpp` drives the grid solver in `smoke.hpp`. It transports heat, soot, velocity and two rolling sets of flow coordinates. Buoyancy, expansion, a pressure solve and vorticity confinement drive the large forms. The ray marcher in `shade.hpp` adds finer turbulence in the advected coordinates, light extinction along the sun and sky directions and energy scattered from hot regions. `grit.hpp` handles flying fragments, streaks, cinders and glare.

`muzzle.cpp` renders the same unsteady gas field and particle paths from two angles. `splash.cpp` builds water columns from a moving particle cloud and a folding crown, then renders their volume, foam, droplets and surface reflection. `wake.cpp` transports bubbles and rippling whitecaps along periodic flow lines.

`make.py` compiles the generators with Apple clang, renders one effect at a time, closes the smoke and flame loops with a motion-aware overlap, recovers local contrast and packs the final atlases. Rebuild on Apple silicon from the project root using NumPy, SciPy and Pillow.

```sh
.local/py/bin/python Art/Effects/make.py --workers 2
.local/py/bin/python Art/Effects/check.py --install
```

Select one or more names to rebuild a subset. Run the checker without `--install` to validate the installed game assets.

```sh
.local/py/bin/python Art/Effects/make.py smoke signal
.local/py/bin/python Art/Effects/check.py --install smoke signal
.local/py/bin/python Art/Effects/check.py
```

The valid names are `blast dust flame muzzle jet smoke signal splash wake`. Rendering creates disposable raw frames under work. With those frames available, `make.py --pack-only` skips simulation. For quick look development, run `Art/Effects/preview.sh study --grid 92 --size 192 --stride 2 --end 64 --event blast`.
