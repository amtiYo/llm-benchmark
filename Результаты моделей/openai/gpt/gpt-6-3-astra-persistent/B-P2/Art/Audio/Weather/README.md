# Breakwater weather sound bank

[Ready](Ready) holds 18 distinct 48 kHz mono PCM16 WAVs, totaling 123.316 seconds and 11.291 MiB. Seven continuous layers carry the weather between eleven one-shot events. [Clips.csv](Clips.csv) lists playback mode, duration, suggested gain, measured true peak, loudest 31 ms, RMS, loop seam and file hash. [SOURCES.md](SOURCES.md) identifies every field recording and how the sound was transformed.

## Mixing the front

Use the gains below as starting points before listener exposure, occlusion, distance and master limiting. Wind and rain use independent continuous pairs. For each normalized intensity t, blend the lighter layer by cos(t π/2) and the heavier one by sin(t π/2). Multiply the pair by a separate overall amount to fade in from calm or clear skies. Keep the loops running while the front passes. Starting from different offsets helps separate local weather across the island.

|Loop|Seconds|Gain|Role|
|---|---:|---:|---|
|WRain|9.581|0.14|Widely spaced splashes on leaves and paving|
|WDownpour|8.791|0.19|Dense curtain with runoff and low spray|
|WRoof|9.227|0.15|Rain tapping on roof and pane, sheltered wind behind glass|
|WOvercast|9.843|0.11|Soft coastal pressure, distant pines and low wind|
|WGale|8.311|0.16|Stronger gusts with eddies, air in a gap and sheltered lee|
|WLeaves|9.017|0.10|Nearby canopy, individual needles, twigs and rustling branches|
|WLines|8.667|0.09|Wind in cables and rigging, scattered halyard knocks|

Bring WLeaves up near trees and WLines near docks, guy wires and exposed railings. Fade them down under shelter. The test mix reduced open rain to 12 percent and wind to 23 percent indoors, introducing WRoof in proportion to rain. Each loop has a different duration so accents drift against one another.

|Event|Seconds|Gain|Character|
|---|---:|---:|---|
|WGust0|2.474|0.22|Quick gust over open ground|
|WGust1|3.719|0.22|A heavier front buffeting the listener|
|WGust2|3.193|0.22|Gust passing through nearby pines|
|WGust3|4.173|0.22|Long howl and return eddy near an obstruction|

## Lightning

Choose one complete report per strike. The clips contain the leading edge and its rolling decay, with no preceding travel delay apart from the attack contour. Schedule the event after the flash according to distance. At a nominal speed of sound of 343 m/s, a flash 686 m away leads its report by about two seconds. Each cue has its own bearing, channel shape and returns. Avoid triggering a new report for every brief flicker within one lightning event.

|Event|Seconds|Gain|Character|
|---|---:|---:|---|
|WThunder0|5.827|0.56|Dry, close pressure crack and a distinct second return|
|WThunder1|6.438|0.54|A branched, staggered crash across a hillside|
|WThunder2|6.917|0.49|Broad midrange clap and delayed lower strikes|
|WThunder3|6.671|0.45|Slower front with filtered ridge reflections|
|WThunderFar0|6.857|0.36|Low roll with a short, soft onset|
|WThunderFar1|6.617|0.33|Long uneven rumble|
|WThunderFar2|6.993|0.32|Remote thunder well behind the front|

## Rebuild and verification

Run the following from the project root. Production uses Python, NumPy, SciPy, FFmpeg and the local [Motors](../Motors) and [Arms](../Arms) signal utilities. The original source files are already stored locally.

```sh
.local/py/bin/python Art/Audio/Weather/build.py
.local/py/bin/python Art/Audio/Weather/check.py
```

- `atmosphere.py` decodes bounded field windows, prepares loop joins, controls dynamics and writes dithered PCM.
- `thunder.py` integrates direct and reflected pressure from a segmented 3D lightning channel with eight secondary branches. Longer paths broaden the pulse and reduce its high frequencies. Separate field recordings and scattered ridge returns provide each rolling tail.
- `rain.py` distributes recorded and synthetic contacts across a changing rain field, including droplet splash, leaves, pane and roof resonances.
- `wind.py` combines Bura recordings made in Vodice, Mediterranean pines, harbor air, wire vibration and short gusts. A cylindrical shedding model follows the gust velocity and wraps the oscillator phase at loop boundaries.
- `weather_sources.py` can restore missing raw MP3s with Python requests. Stored SHA-256 digests reject changed files.
- `inspect_weather.py` generates silent spectral previews and can use the optional classifier described in the [Arms README](../Arms/README.md).
- `check.py` verifies source digests, PCM integrity, loop edges, texture and mix headroom. It reads existing weapon and motor exports for the overlap tests.

The largest loop boundary slope or curvature measured 0.618 times the RMS of the same derivative throughout its loop. A storm passing between open ground and shelter reached −6.73 dBTP. The highest of 52 weapon overlaps was −1.58 dBTP with the tank and WThunder0. The transport sequence reached −6.55 dBTP. These checks cover isolated scripted mixes. Other simultaneous gameplay layers still need master headroom. All checks used in-memory samples and no audio devices.
