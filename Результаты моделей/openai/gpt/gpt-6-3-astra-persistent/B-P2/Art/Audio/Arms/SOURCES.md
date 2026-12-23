# Sound sources

The source files in Raw are public, high-quality MP3 previews of recordings released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Each title links to the contributor’s listing and its license. Raw/sources.json records the exact media URLs, SHA-256 digests and available Openverse index entries.

The original recording titles below identify the source material. The game uses fictional equipment names.

|Local stem|Contributor|Recording|Use in the mix|
|---|---|---|---|
|close|felix.blume|[Rifle Gun Shot AK47. close recording in a shooting range.](https://freesound.org/people/felix.blume/sounds/136399/)|Separate attacks from nine outdoor takes. Used in the main report transient and fragment blast.|
|range|johanwestling|[gun_9mm_15m_in_front_m10.wav](https://freesound.org/people/johanwestling/sounds/377789/)|Five distinct range reports. Late returns supply outdoor space. Short filtered attack excerpts add sidearm character.|
|field|michorvath|[AR15 rifle shot from 50 yards away](https://freesound.org/people/michorvath/sounds/427597/)|Filtered low and middle bands from the field microphone for distant shots and the later blast body.|
|carbine|michorvath|[AR15 pistol shot](https://freesound.org/people/michorvath/sounds/427598/)|A brief high-passed attack and early reflection under the carbine, automatic and sidearm voices.|
|short|michorvath|[9mm pistol shot](https://freesound.org/people/michorvath/sounds/427592/)|The sidearm body and a separately cut exterior decay.|
|marksman|qubodup|[Sniper Shot Echoey](https://freesound.org/people/qubodup/sounds/815476/)|A short upper-mid attack detail and a separate fading return for longer reports.|
|mg|qubodup|[50 Cal MG](https://freesound.org/people/qubodup/sounds/239138/)|Isolated sections of six attacks, shaped below 3.3 kHz as short low-mid pulses.|
|rocket|qubodup|[Rocket Launch.flac](https://freesound.org/people/qubodup/sounds/182794/)|Three ignition and motor pairs retimed separately. A short filtered motor section also colors heavy flybys.|
|boom|qubodup|[Explosion](https://freesound.org/people/qubodup/sounds/182429/)|Low-frequency combustion and reflected energy for heavy ordnance and the fragmentation blast.|
|gear|jackthemurray|[AR15 M4 Gun Hardware Magazine Movement Sounds](https://freesound.org/people/jackthemurray/sounds/393732/)|Individual mechanical and glove movements edited into weapon and reload actions, equipment, impacts and small hardware.|
|bolt|jackthemurray|[Glock 19 Handgun Pistol Slide Cocking Sounds](https://freesound.org/people/jackthemurray/sounds/393734/)|Small clusters of clacks and slides timed to moving parts, empty clicks and hand movement.|
|slide|blaukreuz|[slide_big_4.wav](https://freesound.org/people/blaukreuz/sounds/459641/)|Metal device travel and isolated clicks for latches, hand movements and metallic contacts.|
|brick|jackthemurray|[Brick dropped on other bricks](https://freesound.org/people/jackthemurray/sounds/429402/)|Small pieces of the initial crack, scrape and bouncing debris. Transposed for hard surfaces, dirt, wood and blast fragments.|
|wood|jackthemurray|[Cabinet Door Close](https://freesound.org/people/jackthemurray/sounds/433587/)|Short cabinet resonance, filtered and repitched as the body of wooden impacts.|
|paper|jackthemurray|[Flipping through a book - v2](https://freesound.org/people/jackthemurray/sounds/429398/)|Short, time-compressed page rustles and a closing thump for fibers, debris and soft impacts.|
|water|Sara Lana via felix.blume|[Water Splash](https://freesound.org/people/felix.blume/sounds/434978/)|Short splash and spray sections, high-passed and accelerated under procedural water droplets.|
|bird|qubodup|[Shotgun Shots.flac](https://freesound.org/people/qubodup/sounds/184418/)|Three isolated attacks and separate filtered late energy shape the Gannet report.|
|lift|AugustSandberg|[Bolt Action Rifle Reload](https://freesound.org/people/AugustSandberg/sounds/508747/)|Individually retimed latch, lever, stops, extraction and chamber sounds. Light contacts add texture to the hull bounces.|
|long|qubodup|[Sniper Fire](https://freesound.org/people/qubodup/sounds/182790/)|Four isolated attacks and separate rolling exterior returns for the Peregrine.|
|center|LilMati|[Centerfire Rifle Gun Shot 01.wav](https://freesound.org/people/LilMati/sounds/411567/)|Bright upper transient and independently timed outdoor echoes for both airdrop weapons.|
|woods|cognito perceptu|[carbine single.wav](https://freesound.org/people/cognito%20perceptu/sounds/46655/)|Opening bark and wooded reflections, filtered to leave space for the Peregrine action.|

qubodup credits public-domain US government footage as the original material for the marksman, machine gun, rocket and explosion recordings. Water Splash was recorded by Sara Lana during the SemiSilent residency in Romania.

All final cues were newly assembled for Breakwater. The offline signal path decodes each source to mono, selects and filters individual moments, layers original synthesized pressure waves, material responses and exterior reflections, controls peaks and dithers the final 48 kHz PCM16 audio. Exact edits, timings and seeds are in the Python sources.
