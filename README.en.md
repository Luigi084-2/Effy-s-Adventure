<p align="center"><img src="docs/icone.png" width="180" alt="Effy's Adventure"></p>
<h1 align="center">Effy's Adventure</h1>
<p align="center"><b>A little girl, a sword, and a whole universe to save.</b><br>A free 3D role-playing game for Windows and Linux, by <b>Luigi LAPLACE</b>, for Effy</p>
<p align="center"><a href="../../releases/latest"><b>Download</b></a> · <a href="README.md">Français</a></p>

![Title screen](docs/captures/titre.jpg)

One morning, Effy's computer receives a message from Mars: Crados, a giant gorilla, wants to put out every star. Effy takes down her great-grandmother's sword and sets off with Belle the cat, Maurice the alien, Vicky the terrier, Fox the fox, her friend Timéo and her cousin Aurora.

- A full story in five acts and forty chapters, with side quests and optional conversations: more than twenty hours
- Seven heroes, each with their own weapons, techniques and special attack
- Five regions (countryside, Mars, China, Nevada, Crados' fortress), 57 areas and a 50-floor tower
- Stairs, ladders, rope bridges, terraces and ravines to explore
- Turn-based battles with time gauges; enemies are visible on the map
- Round minimap, and a full level map in the menu
- Every companion's weapon can be upgraded five times at the forge
- Magic spheres for every party member, growing with you; levels up to 99
- Help cards the first time you meet an item, a weapon or a sphere
- Vulkan renderer with OpenGL 3.3 fallback, from integrated graphics to high-end cards
- FSR 1 upscaling, built-in ×2 or ×3 frame generation, variable refresh rate option
- Xbox controller or keyboard and mouse, fully remappable
- Automatic updates on Windows, deb and rpm

The game's text is currently in French. Dialogue and areas are plain text files; models (GLB), textures, music (OGG) and sounds can be replaced without recompiling (see [docs/CREER.md](docs/CREER.md)), and translations are welcome.

| | |
|---|---|
| ![Village](docs/captures/famille.jpg) | ![Ladder](docs/captures/echelle.jpg) |
| ![Level map](docs/captures/carte.jpg) | ![Forge](docs/captures/forge.jpg) |
| ![Shop](docs/captures/kiosque.jpg) | ![Barracks](docs/captures/casernes.jpg) |
| ![Great Wall](docs/captures/escalier.jpg) | ![Battle](docs/captures/combat.jpg) |

Build: `cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build`

<p align="center"><img src="docs/studio.jpg" width="420" alt="RezoPC"></p>

A game by **Luigi LAPLACE**. Story: **Justine Francart**. Studio: **RezoPC**. Programming, models, music and scenery made with Claude. Instruments: FluidR3 soundfont. Licence: [GPL-3.0](LICENSE).
