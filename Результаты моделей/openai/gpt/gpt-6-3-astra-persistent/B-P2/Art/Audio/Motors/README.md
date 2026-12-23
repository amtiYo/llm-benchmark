# Breakwater vehicle and airlift audio

Ready contains 98 unique 48 kHz mono PCM16 WAV files. The bank includes 29 continuous loops and 69 one-shots, totaling 315.864 seconds and 28.922 MiB. [Clips.csv](Clips.csv) records each duration, suggested linear gain, peak, loudest 31 ms, average level, loop boundary check and SHA-256 digest. [SOURCES.md](SOURCES.md) identifies every field recording and its use.

## Vehicle cues

The engine pairs run continuously and can be blended independently for nearby vehicles. The source loops include gentle RPM fluctuation, a distinct exhaust and airbox for each piston vehicle, and separate blade pressure and turbine layers for the helicopter and turboprop.

|Suffix|Vehicle|Idle and loaded reference|Additional travel layer|
|---|---|---|---|
|0|Lancer 8×8|48 Hz and 108 Hz combustion|VTrack, plus VRumble at lower gain|
|1|R-14 patrol RHIB|60 Hz and 135 Hz combustion|VWake|
|2|A-38 Shrike|31 rotor turns per 5.54925 s loop, four blades|Airflow already in VDrive2|
|3|Jackal|44 Hz and 99 Hz combustion|VRumble|
|4|Cairn 74|54 Hz and 121.5 Hz combustion|VTread|
|5|Skua T.9|690 and 1850 RPM, five propeller blades|VGust|
|6|Lucerna 13|Twin V12 engines at 630 and 2280 RPM nominal|VJetWash|
|7|Tramontana Q7|Parallel twin at 1350, 3240 and 7200 RPM|VRumble|

For Lancer, R-14, Jackal and Cairn, smooth a normalized load p from speed and throttle. Start with rate = 0.96 + 1.77 p. Use idle pitch clamped to 0.85–1.82 and loaded pitch equal to rate / 2.25 clamped to 0.56–1.26. The loaded fraction c is smoothstep(0.18, 0.48, p). Equal power weights cos(c π / 2) and sin(c π / 2) ease the transition. A pitch near 1.0 at normal operating speed suits both Shrike layers. Blend those directly by load and ramp the pitch with the engine spool.

|Keys|Trigger|Suggested gain|
|---|---|---|
|VIdle0–7, VDrive0–7|One continuous pair per active vehicle|0.28|
|VTrack, VRumble, VWake|Continuous motion layers scaled by speed|0.13|
|VTread|Cairn track run scaled by speed and pivot|0.15|
|VGust|Skua airspeed layer|0.16|
|VAltitude|Skua terrain warning|0.18|
|VStall|Skua stall horn|0.16|
|VJetWash|Lucerna impellers, transom pressure and foam|0.16|
|VGearUp, VGearDown|Retract or extend the Skua undercarriage|0.33|
|VFire|Continuous burning wreck|0.24|
|VStart0–7|Ignition, alongside the engine fade-in|0.36|
|VBoard0–7, VDoor0–7|Enter and dismount|0.36|
|VBrake0–7|Hard stop, reverse thrust or aircraft touchdown|0.32|
|VHit0–7|Hull strike by vehicle kind|0.40|
|VCrash0–7|Heavy collision, scaled by impact|0.55|
|VBelt0, VBelt1|Select the primary or secondary vehicle weapon|0.31|

## Cairn 74

Both V12 layers are eight seconds long. At native speed VIdle4 contains 36 complete firing orders and VDrive4 contains 81. A field recording provides the body of the engine, with separately timed exhausts, combustion, injectors, twin compressors and clutch whine. VTread resolves two track runs, each with 448 shoe contacts in seven seconds. Match the 15.82016 cm pitch in [TankPose.inl](../../Motor/TankPose.inl) with a playback rate near speed in cm/s divided by 1012, clamped to 0.48–1.46. Hull rotation also advances the track runs when pivoting in place.

|Keys|Trigger|Suggested gain|
|---|---|---|
|GTank0–3|Near main gun, 2.819 s including recoil, breech movement and field returns|0.62|
|GFTank0–1|Distant main gun, 3.276 s including filtered outdoor reflections|0.50|

Use one variant per shot, with the same near and far crossfade as the other vehicle weapons. The coaxial uses the existing [Arms](../Arms/README.md) bank.

## Skua T.9

Each six-second loop contains an integer number of full propeller revolutions. VIdle5 carries 69 turns at 57.5 Hz blade passage, VDrive5 carries 185 at 154.167 Hz. A variable time correction stabilizes the propeller field recording against flyover Doppler. Five distinct synthetic blade profiles provide the pressure pulses, gearbox, tip hiss and trailing wash. Separate intake and compressor layers follow the power setting.

For normalized propeller RPM p, use rate = 1 + 1.68116 p. Clamp the idle pitch to 0.76–1.94 and the drive pitch to rate / 2.68116 clamped to 0.52–1.11. Use the same equal-power mix as the piston vehicles with c = smoothstep(0.21, 0.54, p). During VStart5 the compressor catches near 0.43 s. Fade the continuous pair up to operating level over the first 1.67 s. Drive VGust independently with normalized airspeed u, near silence below 0.09, rising to full gain at 0.91, and pitch 0.78 + 0.42 u. This 8.32 s layer carries canopy flutter and intermittent skin rattles.

Start VGearUp or VGearDown alongside the 1.15 s gear animation at native rate. Each contains 55,200 samples including the cockpit selector, changing hydraulic load, three wheel locks and the final relay release. VBrake5 places main tire chirps at contact and the nose tire 0.252 s later. VBoard5 and VDoor5 combine webbing, harness, canopy movement and latch. VHit5 and VCrash5 cover skin impacts and heavier crashes.

VAltitude contains two short pulses and a longer two-tone burst, totaling 0.500 s. VStall is a lower-pitched twin-reed buzzer over 0.550 s. Use native pitch. Play one cycle per second while its condition holds, giving the terrain signal priority.

## Lucerna 13

VIdle6 and VDrive6 are eight seconds long. Port and starboard engines play together inside each file. The primary governor moves from 630 to 2280 RPM and the other from 645 to 2265 RPM, creating slow interference. Each one has its own pressure, intake, injection and compressor layers. Start VStart6 at native pitch and fade the pair in from 0.17 to 1.06 s. The two starters engage separately, with the engines catching near 0.43 and 0.64 s.

- Use a single pair near the aft engine bay. For normalized load p set rate to 1 + 2.61905 p. Set idle pitch to clamp(rate, 0.85, 2.25) and loaded pitch to clamp(rate / 3.61905, 0.48, 1.08). Mix the pair with equal-power weights at c = smoothstep(0.22, 0.46, p).
- VJetWash is a 9.125 s loop made from the combined wake of both jets. Place it midway between the two Wake sockets in [Interceptor.inl](../../Motor/Interceptor.inl). At normalized speed u use pitch 0.82 + 0.29 u and weight smoothstep(0.062, 0.884, u). VBrake6 supplies the separate bucket reversal, transom slap and water returning along the hull.
- VBoard6 and VDoor6 use a release lever, opposed latches, padded door contact and a wet deck step. VHit6 covers an individual armor strike. VCrash6 includes deformation and water thrown back against the wheelhouse.

## Tramontana Q7

VIdle7, VMid7 and VDrive7 are eight-second loops. They cover 90, 216 and 480 complete firing orders. Only two neighbors contribute at a time. VStart7 runs for 1.583 seconds, with a first catch near 0.495 s. Fade in the active motor mix from 0.397 to 1.08 s. VBoard7 and VDoor7 contain the rider stepping onto and off the grate, cloth contact and saddle compression. VBrake7, VHit7 and VCrash7 follow the existing suffix pattern.

For normalized load p, use r = 1 + 4.333333 p, a = π / 2 × smoothstep(0.10, 0.23, p) and b = π / 2 × smoothstep(0.47, 0.73, p).

|Name|Pitch|Weight before the master gain|
|---|---|---|
|VIdle7|clamp(r, 0.80, 2.00)|cos(a)|
|VMid7|clamp(r / 2.4, 0.53, 1.88)|sin(a) cos(b)|
|VDrive7|clamp(r / 5.333333, 0.52, 1.08)|sin(b)|

In the test mix, all three layers use the same 0.28 master gain. The highest combined peak measured −8.02 dBTP during a ride with impacts, braking and dismount.

## Ponte Alto bridge

|Key|Placement and timing|Gain|
|---|---|---|
|VSpanRelay|Lever contact followed by the contactor in its cabinet, 0.482 s|0.31|
|VSpanBell|One warning strike at the crossing every 0.76 s. Allow the 1.097 s ring to overlap.|0.40|
|VSpanGate|Gear motor and crossing arm, 1.650 s. The rubber stop answers at 1.495 s.|0.38|
|VSpanDrive|The main hydraulic groups, 6.600 s seamless loop. Fade over 80 to 150 ms at each end of travel.|0.37|
|VSpanHigh|Upper travel stop and pressure release, 1.893 s|0.54|
|VSpanLow|Leaf seating and latch, 2.341 s|0.60|

The pressure and tooth components follow two slightly different shaft speeds. The warning bell and end plates have separate resonances. The loudest assembled crossing sequence measured −5.36 dBTP at the listed gains.

## Transport and other aircraft

|Keys|Trigger|Suggested gain|
|---|---|---|
|VCabin|D-76 interior loop|0.22|
|VAirlift|D-76 exterior loop, blend in as the cargo bay opens|0.26|
|VRamp|Play once 3.8 s before the green signal|0.46|
|VGreen|Twin panel buzzer with relays, beginning on green|0.35|
|VJet0, VJet1|Play at each escort event, with the pass and Doppler already baked in|0.48|
|VJetFar, VDrone|Distant aircraft and reconnaissance engine loops|0.19|

The main hydraulic actuator and the folding lip track the motion in Art/Motor/Airlift.inl. VRamp runs for exactly 182400 frames. The escort peaks occur 0.188 and 0.278 seconds after their respective cues.

These gain suggestions precede attenuation, occlusion and final mix control. A silent transport sequence at these settings reached −8.91 dBTP. Seven vehicle sequences with starts, motion, weapon changes, impacts, collisions, braking and exit reached a maximum of −5.11 dBTP. The Cairn test included two main-gun shots 4.27 seconds apart. The Skua sequence reached −8.95 dBTP with airspeed wash, pilot warnings and both gear cycles. Lucerna reached −7.46 dBTP during a sequence that included two impacts, an impact with the shore and reverse thrust. The in-game mix also needs headroom for combat and the surrounding scene.

## Offline production

Run the following from the project root using the existing Python environment, NumPy, SciPy and FFmpeg. The PCM files and sources are already local.

```sh
.local/py/bin/python Art/Audio/Motors/build.py
.local/py/bin/python Art/Audio/Motors/check.py
```

- `console.py` provides filtered waveform synthesis, moving level correction, phase-aware loop joins, circular processing, soft saturation and PCM dither. It shares signal utilities and foley sources with [Arms](../Arms/README.md).
- `flight.py` renders the transport, escort flybys, reconnaissance aircraft and helicopter. `ground.py` synthesizes firing pulses, bank timing and valve transients for the other engines.
- `surfaces.py` adds tire rumble, tread and suspension, foam and burning fuel. `controls.py` handles panel, ramp, selector, entry, start and exit cues. `collision.py` handles hard stops, hull hits and crashes.
- `cairn.py` builds the V12, treads, hull hits and hatches. `main_gun.py` builds the shot, counterstroke and exterior returns.
- `quad.py` builds the parallel twin, retimes field pressure pulses, synthesizes the belt and housings and fits the rider, suspension and crash cues.
- `span.py` renders the Ponte Alto crossing, pressure drives, gate and end contacts.
- `skua.py` synthesizes the five-blade pressure train, compressor, canopy, undercarriage and airframe. `air_warning.py` models the warning driver, horn and cockpit speaker.
- `lucerna.py` fits measured engine pressure bands to both marine governors, combines a separate transom response for each engine and renders jet noise, deck and hull cues.
- `sources.py` can restore missing raw MP3s from their recorded public URLs using Python requests. The stored hashes reject changed files.
- `check.py` verifies source checksums, unique outputs, PCM headers, oversampled peaks, DC, trigger timing, firing orders, loop seams and representative mixes. The largest measured boundary slope or curvature was 0.650 times the RMS of the same derivative throughout its loop.
- `inspect_sound.py` supplies spectral analysis and optional Pillow diagnostics. Optional category checks share the YAMNet setup described in [Arms](../Arms/README.md).

Checks use in-memory arrays. No audio devices were opened.
