# Island audio

The field recordings are CC0. Raw/source.json lists each credit, page, license, CDN location and SHA-256 digest. Breakwater draws its shore from [vkrajcin on Janice beach](https://freesound.org/people/vkrajcin/sounds/671271/) and [Tom_Kaszuba's shore recording](https://freesound.org/people/Tom_Kaszuba/sounds/659002/). The foliage and open air beds use [Anya_Media's trees in wind](https://freesound.org/people/Anya_Media/sounds/523389/). [Ozigosi's Mediterranean field ambience](https://freesound.org/people/Ozigosi/sounds/581283/) contributes insects. Independent locations sound four calls each from [Kimskell's blackbird](https://freesound.org/people/Kimskell/sounds/628029/) and [Kinoton's seagulls](https://freesound.org/people/Kinoton/sounds/468080/).

The four score pieces are original compositions programmed for Breakwater. Individual orchestral notes and drum strikes come from the [Versilian Studios Chamber Orchestra 2 Community Edition](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e), released under [CC0](https://github.com/sgossner/VSCO-2-CE/blob/440300901dfe9275fd84e0b7763af1f8443ae62e/LICENSE). The source selection and revision are in orchestra.py. The interface palette, heart and pressure tones are original synthesis.

To reproduce the sounds, run the following from the root of the project in an offline Python 3.12 environment with NumPy, SoundFile, SciPy and FFmpeg. The optional acquire.py and orchestra.py restore any missing source audio from its public origin. The bank includes all sound families in one PCM file. Playing the game requires none of the authoring libraries.

```sh
python Art/Audio/Island/cues.py
python Art/Audio/Island/ambience.py
python Art/Audio/Island/score.py
python Art/Audio/pack.py
```

All authoring and diagnostic scripts process samples in memory or write files without playback.
