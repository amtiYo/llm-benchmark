# Destruction and offshore fire

The 44 one-shots in Ready are signed, little-endian PCM16 mono at 48 kHz. They total 117.111 seconds and 10.724 MiB with headers. [Clips.csv](Clips.csv) contains timing, mix, checksums and acoustic measurements. The gain values below are linear before distance, occlusion and final mix control.

|Keys|When to use|Near gain|
|---|---|---|
|DBlast0–3|Direct cannon or rocket detonation|0.57|
|DShell0–3|Offshore shell impact, heavier pressure and longer field returns|0.61|
|DPass0–3|Incoming shell. Start 860 ms before the impact sound at normal pitch|0.25|
|DFar0–3|Distant detonation, including distant artillery and grenades|0.34|
|DWreck0–2|Vehicle or fuel destruction, with a second burst, twisting metal and a crackling fire tail|0.55|
|DWater0–2|Water detonation, submerged pressure and a falling spray column|0.54|
|DWash0–1|Returning offshore curtain, rolling foam and scattered impacts|0.27|
|DCave0–2|Nearby structural collapse. The supports go first, then the walls and core|0.46|
|DDistant0–1|Distant collapse, with softened upper bands and outdoor echoes|0.30|
|DGlass0–2|Full pane fracture followed by falling shards|0.24|
|DStone0–2|Stone, plaster, roofing or concrete breaking away|0.29|
|DSteel0–2|Panel failure, frame flex and loose metallic parts|0.26|
|DWood0–2|Fractured timber, planks or trees|0.27|
|DEarth0–2|Loose soil, aggregate and sandbags|0.22|

Use a fresh variant for neighboring events. An incoming DPass contains just the approach. At playback rate `p` it lasts `0.86 / p` seconds. If adding a travel delay, apply the same delay to its impact. DFar and DDistant each contain a full distant perspective. The close frag and continuous wreck fire remain in the sibling banks as GFrag and VFire. Start the sustained fire under the latter part of DWreck when needed.

For a large water impact, begin DWash about 0.7–1.2 seconds after DWater. Its rolling crest arrives another 1.06–1.41 seconds later. Each includes the late reflections from land. Keep DWash sparse during a rapid volley so individual splashes remain distinct.

DCave includes the materials of the whole house. Its strongest contacts fall 0.72 to 1.30 seconds after failure, matching the timing of the rubble heaps. In a cascading break, prioritize the collapse and a few individual fragments around the listener. Independent small pieces are most distinct when they have room to decay.

## Offline production

From this directory use `../../../.local/py/bin/python build.py`. The scripts need Python 3.11 or newer, NumPy, SciPy, ffmpeg and the sibling Motors and Arms audio source directories. The local MP3 inputs are already present. The optional `sources.py` restores missing local donors by URL and verifies their checksums. See [SOURCES.md](SOURCES.md) for recording credits, license links and transformation notes.

- `exterior.py` models clusters of early reflections and late scattered returns. It synthesizes the changing pitch and turbulent pressure of each incoming round.
- `ordnance.py` combines field recordings with leading pressure pulses, the delayed ground return, low rumble and debris.
- `fractures.py` uses each material’s own impulse and contact sounds. Individual fragments keep their pitch and energy loss across progressively closer bounces.
- `wrecks.py` shapes fire and metal tails, pressure below the surface and delayed spray.
- `afterwash.py` builds broad surges from breaking waves, pressure bands, near foam and a curtain of scattered impacts at different ranges.
- `collapse.py` orders support cracks, descending walls, heavy slab contacts, loose pieces, settling and distance.
- `stage.py` provides filtering, time transforms, pressure control and final PCM conversion. `inspect_sound.py` can optionally draw spectrograms with Pillow.
- `check.py` checks source hashes, unique cues, format, DC, 4× true peaks, endpoints, low pressure, distant damping, the downward pitch change of each DPass and the peak time of each collapse. Across 24 representative overlapping events at the listed gains, the highest true peak was −3.16 dBTP. These checks use signal arrays without sound output.
