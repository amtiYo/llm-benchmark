# Riptide · Asset credits

## Original work

The islands, town layouts, bridges, characters, foliage, equipment, vehicles, buildings and offshore structures are generated for this game. The generators live in [Tools](Tools), with runtime assembly, simulation, shaders and animation in [Source](Source) and [Tools/Surfaces](Tools/Surfaces). No stock map, third-party 3D model or gameplay kit is used. Unreal Engine’s empty Entry level hosts the game.

[The sound studio](Tools/Audio/studio.py) synthesizes the music, ambience, engines, movement and action sounds from waveforms, filters and noise. [The mixer](Source/Riptide/RiptideWave.cpp) performs distance attenuation, spatialization, effects and score transitions during play.

## Photography

[Poly Haven](https://polyhaven.com) supplies the following [CC0](https://polyhaven.com/license) photographic sources. [The material build](Tools/Surfaces/build_maps.py) grades the imagery, packs material channels, and combines them with generated texture detail.

* **Sky** · [sunflowers_puresky](https://polyhaven.com/a/sunflowers_puresky), [table_mountain_1_puresky](https://polyhaven.com/a/table_mountain_1_puresky), [kloofendal_48d_partly_cloudy_puresky](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky), [kloppenheim_03_puresky](https://polyhaven.com/a/kloppenheim_03_puresky)
* **Land** · [leafy_grass](https://polyhaven.com/a/leafy_grass), [sand_03](https://polyhaven.com/a/sand_03), [brown_mud_dry](https://polyhaven.com/a/brown_mud_dry), [rock_face_03](https://polyhaven.com/a/rock_face_03), [aerial_grass_rock](https://polyhaven.com/a/aerial_grass_rock)
* **Detail maps** · [worn_asphalt](https://polyhaven.com/a/worn_asphalt), [rough_concrete](https://polyhaven.com/a/rough_concrete), [fine_grained_wood](https://polyhaven.com/a/fine_grained_wood), [denim_fabric](https://polyhaven.com/a/denim_fabric), [rusty_painted_metal](https://polyhaven.com/a/rusty_painted_metal), [dark_rock_02](https://polyhaven.com/a/dark_rock_02), [bark_brown_02](https://polyhaven.com/a/bark_brown_02)

## Typography

[Barlow and Barlow Condensed](https://github.com/jpt/barlow), copyright 2017 The Barlow Project Authors, are provided under the [SIL Open Font License 1.1](Tools/Type/OFL.txt). The game uses a raster atlas built from Barlow Black Italic, Barlow SemiBold and Barlow Condensed Bold. The symbols were drawn specifically for Riptide.

## Engine and tools

The project uses Unreal Engine 5.9 by Epic Games and its Procedural Mesh Component plugin. Python, Blender and the development dependencies are authoring and validation tools. Their use does not require installing them to play the packaged game.
