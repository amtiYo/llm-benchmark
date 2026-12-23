# Breakwater equipment audio

Ready contains 54 mono PCM16 WAV files at 48 kHz. The bank spans 44.979 seconds and uses 4.12 MiB. [Clips.csv](Clips.csv) lists every duration, suggested gain, level measurement and SHA-256 digest. [SOURCES.md](SOURCES.md) identifies and credits the six dedicated and twelve shared CC0 recordings.

## Playback

The installation cues match [Fittings.inl](../../Arms/Fittings.inl). Start them at phase zero. The initial garment movement, contact at 0.571, closing catch near 0.65 and return to the original hold are already timed inside each file.

|Cue|Use|Duration|Suggested gain|
|---|---|---|---|
|GFitCan|Cove 07. The short metal turn follows the contact.|1.720 s|0.36|
|GFitMX|AER MX/3. Includes the spring fold at the end of installation.|1.440 s|0.36|
|GFitLamp|Beam L-4, including the compact P-45 housing.|1.260 s|0.36|
|GFlipUp|Bring the companion optic in line. The stop lands at 0.277 s.|0.365 s|0.37|
|GFlipDown|Move it to the side. The stop lands at 0.293 s.|0.391 s|0.37|
|GLampOn|Press and release the momentary switch.|0.204 s|0.32|
|GLampOff|A distinct off pulse and slower release.|0.215 s|0.32|
|GNVDown|Lower the Tern N-2. The slide opens at 0.173 s and seats at 0.535 s.|0.760 s|0.34|
|GNVUp|Lift the Tern N-2. Release at 0.225 s and stow at 0.587 s.|0.760 s|0.34|
|GShove0–1|Weapon bash, from the start. The rush dips at phase 0.34 to leave room for the hit sound.|0.568 s|0.39|
|GQuiet{key}0–3|Close reports with equipment fitted. Use one variant per shot.|See below|0.42|
|GQuietBoltLast0–1|Last round in the Peregrine. Leaves the action open.|1.307 s|0.42|
|GQFar0–2|Three shared distant perspectives. Choose one as the close sound fades.|0.756–0.840 s|0.29|

|Key|Duration|Mean drop in the initial 38 ms|
|---|---|---|
|Carbine|0.611 s|7.07 dB|
|DMR|0.923 s|7.18 dB|
|SMG|0.438 s|8.12 dB|
|Pistol|0.539 s|7.79 dB|
|LMG|0.732 s|6.66 dB|
|Shotgun|0.869 s|7.47 dB|
|Bolt|1.307 s|8.85 dB|

These figures compare the highest 38 ms RMS window in each opening 65 ms against the corresponding [weapon bank](../Arms/README.md) variant. Linear gains were 0.42 fitted and 0.62 plain. The hardware sound stays close, especially on the Vela, Atlas and P-45. The exterior reflections fall away more quickly. Keep the action clips and bolt reports at normal playback speed for animation sync.

## Lark and Carrick

[FireSupport.inl](../../Arms/FireSupport.inl) drives these gestures. Begin the close handling clips at the start of the corresponding action. Play the contact and release clips at the indicated events. Allow the game to interrupt the sustained smoke loop independently.

|Cue|Event|Duration|Suggested gain|
|---|---|---|---|
|GSmokeDraw|Start Smoke|0.567 s|0.35|
|GSmokeThrow|Release at phase 0.62|0.347 s|0.36|
|GSmokeBounce0 or GSmokeBounce1|World contact|0.284 or 0.293 s|0.405|
|GSmokePop|Cloud appears|0.795 s|0.51|
|GSmokeHiss|Start with the pop. Loop during emission and fade over the last 0.2–0.5 s.|4.640 s|0.286|
|GPackPlant|Start Plant|1.140 s|0.36|
|GPackToss|Start Toss|0.870 s|0.36|
|GPackClick|Start Remote. Includes thumb contact at 0.3174 s.|0.690 s|0.367|
|GPackStick|World contact. The Plant clip leaves room at 0.7182 s.|0.418 s|0.48|

support.py combines filtered jacket, fabric and closure sounds with the equipment recordings. It adds original movements, shell resonances, air pressure, the controller tone and short outdoor reflections. The sustained hiss uses periodic turbulence in five frequency bands, irregular high-frequency bursts and short reflections. The loop boundary measures 0.050 of the RMS sample step and 0.059 of the RMS second difference. Five full action mixes peaked at −11.08 dBTP at the proposed levels.

## Rebuilding and verification

Run from the root with the project's Python, NumPy, SciPy and FFmpeg. Pillow is used for the optional charts. The included sources allow an offline rebuild. The generators and checks open no audio devices.

```sh
.local/py/bin/python Art/Audio/Kits/build.py
.local/py/bin/python Art/Audio/Kits/check.py
.local/py/bin/python Art/Audio/Kits/inspect_kits.py
```

- cove.py combines isolated microphone transients with short pressure envelopes, damped resonances, a pneumatic impact, receiver and slide movements, and scattered outdoor reflections. It gives the seven weapons separate timbres. The final bolt cycle omits closure.
- hardware.py times cloth, contact sounds, ratchet teeth, optical mount clicks and switch returns. The MX installation includes the initial fold. Subsequent optic flips have independent cues. The separate helmet gestures follow [ArmNight.inl](../../Arms/ArmNight.inl) with the glove reaching for the slide, friction through the tilt, a rubber stop, the spring catch and a short relay sound.
- check.py verifies source hashes, unique PCM data, timing, level, cross-correlation between alternate attacks and silent firing patterns at six frame cadences. The highest of 84 patterns was −9.84 dBTP at the proposed gain. Two complete renders were byte-identical.
- inspect_kits.py writes silent spectral charts under work. An optional --classify run uses the [same independent AudioSet spot check](../Arms/README.md) as the weapon bank. Its broad categories help flag unexpected sounds. Listening tests would still be needed to judge perception in the final game mix.
- kit_sources.py can restore a missing source using its recorded public media URL and checksum.
