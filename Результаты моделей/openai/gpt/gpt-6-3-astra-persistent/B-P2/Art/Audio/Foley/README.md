# First-person movement, treatment and field gear

The 108 WAV files in Ready are signed, little-endian PCM16 mono at 48 kHz. They total 64.813 seconds, 5.938 MiB including headers. Use each basename as the key. [Clips.csv](Clips.csv) contains the duration, playback mode, SHA-256, peak and mix data for each. All gains below are linear before distance, occlusion and final mix control.

## Movement

|Keys|Event|Suggested near gain|
|---|---|---|
|FStepSoil0–5|Boot in grass or dirt|0.34|
|FStepHard0–5|Hard tread on concrete, roof or tarmac|0.34|
|FStepStone0–5|Loose rock and gravel|0.34|
|FStepWood0–5|Floorboards or timber|0.34|
|FStepMetal0–5|Hollow deck or steel platform|0.34|
|FStepSand0–5|Wet beach|0.34|
|FStepWater0–5|Shallow wading|0.34|
|FKit0–3|Separate pack, buckle and sleeve motion|0.13|
|FLeaf0–3|Light contact with bushes and reeds|0.17|
|FLadder0–3|Palm, rung and upright with pack shift|0.26|
|FSwim0–3|One alternating arm stroke|0.28|
|FKick0–3|Heel sweep and trailing foot breaking the surface|0.22|
|FSwimAir0–2|Quick breath, then exhale at the waterline|0.17|
|FPlunge0–1|Medium water entry|0.38|
|FPlunge2–3|Hard water entry with deeper immersion and a longer wash|0.54|
|FJump0–2|Toe-off, webbing rising and sling tension|0.28|
|FLand0–2|Body and kit landing, played alongside one terrain step|0.42|
|FVault0–1|Two hand plants, pull and clearance|0.32|
|FBreath0–3|One complete exertion cycle, index 0 calmest|0.14|
|FPain0–3|Brief, nonverbal reaction and release of air|0.28|
|FProneDown|0.424 s transition onto the elbows|0.34|
|FProneUp|0.365 s rise from the ground|0.29|
|FCrawlGrit0–1, FCrawlHard0–1, FCrawlGrass0–1|One elbow contact and pull over gravel, pavement or grass|0.24|
|FSlideGrit0–1, FSlideHard0–1, FSlideGrass0–1|Complete 0.78 s sprint slide with foot recovery|0.41|

Choose fresh variants without immediate repeats. For runs, vary step pitch within roughly ±5% and select FKit independently. The landing sample already includes the kit. Use a lower step and webbing gain for slow movement. Play FLadder in place of the steel step during climbing. A stroke starts near a multiple of π of the swim phase. Vault hand contacts occur at 159 and 202 ms. After exertion, leave a variable pause between breath cycles as the player recovers.

In open water, play FKick about 30% of one stroke interval after the arm enters. At 154 cm per stroke this gives a delay of 201 ms at 232 cm/s and 136 ms at 344 cm/s. A near gain from 0.19 to 0.28 makes sprinting more noticeable. Choose the kick variant independently and pan it slightly away from the entering hand. Use FSwimAir in place of FBreath while swimming. Trigger FPlunge at first contact, selecting intensity by the incoming vertical speed before it is damped in water. Keep ordinary shore transitions on the wading and swim cues.

Use the ordinary motion gain envelope for the stance clips. For the alternating crawl, play one left or right clip every 46 cm of travel. At full speed, a cue near 1.03 plus a multiple of π of the [ArmMotion](../../Arms/ArmMotion.inl) stride phase lets the elbow settle as the pull begins. The two sides last 451 and 457 ms. Start a slide sound with the action. Its knee and heel targets are 124.8 and 648.2 ms. Both types of motion already include the moving load.

## Descent and equipment

|Keys|Event|Suggested gain|
|---|---|---|
|FChute|Deploy. Main load reaches the harness at 316 ms|0.54|
|FFlutter|Only loop in the bank. 6.928 seconds of canopy movement|0.14|
|FHeal|2.38 s dressing sequence from action start|0.26|
|FPlate|1.58 s plate sequence from action start|0.31|
|FHealSet, FPlateSet|Optional short fastening cues at completion|0.19, 0.21|
|FRadioIn, FRadioOut|Mic switch, narrow-band squelch and channel tones|0.19|
|FChest|Two toggles, hinge and lid. Strongest contact at 269 ms|0.36|

Fade up FFlutter during the latter half of deployment and fade down on cut or landing. FHeal and FPlate follow GearPose.inl. Fade the action track quickly on cancellation. The short Set clips can also be played alone where the game emits just a completion event.

## Regenerating and auditing

From this directory use `../../../.local/py/bin/python build.py`. The scripts need Python 3.11 or newer, NumPy, SciPy, ffmpeg and the sibling Destruction, Motors and Arms audio source directories. The local MP3 inputs are already present. The optional `sources.py` restores missing local donors by URL and verifies their checksums. See [SOURCES.md](SOURCES.md) for recording credits, license links and transformation notes.

- `strides.py` separates tread, shank, material, loose grit and shallow water. `cargo.py` layers webbing, climbing, brush and jumps.
- `prone.py` combines recorded elbows, shoe scrapes, dirt and grass with short grains of surface texture. The scrape loses speed and carries the same brief vibrations as the wrist and camera. Peak 31 ms windows fall at 131–144 ms for the knee and 27–41 ms for the elbows. Twenty-four stance and slide sequences peaked at −11.26 dBTP.
- `bluewater.py` combines lake recordings, boot and spray contacts, hydrophone bubbles, short breaths and synthesized decaying droplets. The open-water entries have a pressure peak at 56–118 ms. Eight muted layered tests of entry, swimming, kicks and exertion reached −7.95 dBTP.
- `breath.py` shapes nonverbal breathing and exertion. `gear.py` renders the canopy, field gear, radio and chest. `stage.py` controls integration levels, filtering, limiting and final PCM.
- `check.py` verifies source hashes, unique cues, format, DC, 4× true peaks, endpoints, animation landmarks, the loop seam and representative simultaneous events. At the listed gains the highest true peak across 35 layered stride patterns was −7.56 dBTP. The canopy and deck landing check peaked at −8.73 dBTP. The loop seam has slope and curvature below 0.48 times their typical RMS.
- `inspect_sound.py FStepSoil0 FStepHard0 -s .34 -i comparison` plots a silent spectrogram with optional Pillow. All checks use arrays with audio output disabled.
