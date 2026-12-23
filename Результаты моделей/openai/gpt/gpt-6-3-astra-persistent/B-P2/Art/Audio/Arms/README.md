# Breakwater weapons and impact audio

Ready contains 206 unique mono WAV files at 48 kHz, 16-bit PCM. The bank runs 159.58 seconds and occupies 14.62 MiB. [Clips.csv](Clips.csv) lists every duration, suggested starting gain, four-times oversampled peak, loudest 10 ms RMS, full RMS and checksum. [SOURCES.md](SOURCES.md) credits all 21 CC0 recordings and explains how each contributed.

## Playback

The weapon keys follow Arsenal.h in order. All clips are one-shots. The two perspectives already contain local action detail or distant field reflections. Choose a variant without immediately repeating the last one. An optional pitch change of ±1.5% works for longer bursts.

|Index|Key|Near duration|Distant duration|
|---|---|---|---|
|0|Carbine|0.880 s|1.149 s|
|1|DMR|1.430 s|1.749 s|
|2|SMG|0.620 s|0.866 s|
|3|Pistol|1.040 s|1.324 s|
|4|Tube|1.630 s|1.967 s|
|5|LMG|0.960 s|1.236 s|
|6|Shotgun|1.184 s|1.481 s|
|7|Bolt|1.968 s|2.335 s|
|8|MG|1.070 s|1.356 s|
|9|Cannon|1.880 s|2.239 s|
|10|Pod|1.290 s|1.596 s|
|11|Coax|0.820 s|1.084 s|

|Files|Cue and timing|Starting gain|
|---|---|---|
|G{key}0–3|Near shot, including muzzle, body, cycling and an outdoor tail|0.62|
|GF{key}0–1|Distant shot, replace or crossfade the near perspective around 45–75 m|0.50|
|GR{key}0–4|Eight carried weapons. Trigger at reload phases 0.222, 0.329, 0.592, 0.728 and 0.841|0.39|
|GS{key}|Full 0.497 s switch gesture, beginning on the Switch cue for the incoming weapon|0.39|
|GBoltLast0–1|Replace GBolt0–3 on the final round in the magazine. No forward stroke or lock|0.62|
|GHull0–2|Plastic hull and brass base touching ground, including diminishing bounces|0.25|
|GDry0–2|Empty trigger|0.41|
|GAim0, GAim1|Shoulder and lower|0.34|
|GCase0–3|Brass touching ground, including diminishing bounces|0.25|
|GPin, GThrow|Begin on draw, then play the second at the 0.62 release point|0.39|
|GBounce0–3|One per grenade contact, scale by bounce energy|0.37|
|GFrag0–2|Fragmentation burst with short pressure front, grit, low body and outdoor decay|0.55|
|GSnap0–5|Close passage of a bullet|0.42|
|GWhiz0–2|Close passage of a cannon round or rocket|0.42|
|GI{material}0–2|Material impact using the exact EStuff spelling. GIWater0–2 covers Splash|0.41|

The Gannet shot carries a fast cycling stroke. The Peregrine close shot includes an independent mechanical layer timed to [ArmSpecial.inl](../../Arms/ArmSpecial.inl). Bolt lift begins at 0.277 s, ejection at 0.465 s, the rear stop at 0.502 s and closure at 0.776 s. Keep playback rate near 1.0 to maintain this alignment. The distant variants omit the near mechanical layer.

These are linear gains before distance, occlusion and final mix control. For a sustained automatic weapon, let the earlier tails run beneath fresh attacks. If voices must be reclaimed, prefer the quietest old tails. A silent 12-pattern check per weapon at the game cadences found a maximum of −4.68 dBTP at the proposed near-shot gain. Other simultaneous sources still need mix headroom.

## Offline production

Run from the project root using the existing Python environment, NumPy, SciPy and FFmpeg. The included sources allow an offline rebuild. The generators decode input samples to memory and never open an audio output.

```sh
.local/py/bin/python Art/Audio/Arms/build.py
.local/py/bin/python Art/Audio/Arms/check.py
```

- `studio.py` handles local decoding, rate conversion, filtering, level matching, oversampled saturation, peak control and final dither.
- `acoustics.py` builds exterior reflections from clusters of early returns, wider distant packets and frequency-dependent diffuse energy.
- `reports.py` assembles near and far perspectives. `airdrop.py` adds separate attack bands and outdoor reflections for the shotgun and bolt rifle. `foley.py` times the moving parts, hardware, fabric and handling cues.
- `impacts.py` models material modes, fracture, grit, air pockets and spray. `transients.py` generates passing shocks, Doppler motion and fragmentation blasts.
- `check.py` checks source hashes, unique cues, format, peak, DC, head and tail conditions, rapid firing both reload rates and full or interrupted bolt cycles. `survey.py` supplies numeric spectral analysis and optional Pillow diagnostics.
- `fetch.py` can restore missing raw MP3s from their recorded public URLs using Python requests. The stored SHA-256 values reject changed inputs.

An optional silent spot check used a small NumPy inference reader in `audit.py` with Google's [YAMNet weights and class labels](https://raw.githubusercontent.com/tensorflow/models/master/research/audioset/yamnet/README.md). To repeat it, provide `h5py`, the [weights](https://storage.googleapis.com/audioset/yamnet.h5) as `work/net/net.h5` and the [class map](https://raw.githubusercontent.com/tensorflow/models/master/research/audioset/yamnet/yamnet_class_map.csv) as `work/net/labels.csv`. The classifier checks broad sound categories only. Its files are unnecessary for playback and production. No monitoring through speakers or headphones took place during these checks.
