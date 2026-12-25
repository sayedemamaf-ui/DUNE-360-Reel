# DUNE — 360° Cycles product reel

## Download

- [Native Blender project (.blend)](DUNE_360_Cycles.blend)
- [Rendered video (.mp4)](DUNE_360_Cycles.mp4)
- [Looping GIF (.gif)](DUNE_360_Cycles.gif)

The native editable project was opened, modified and saved in Blender 4.3.2 from the supplied original DUNE product master. Original product mesh data, material assignments and local transforms were verified unchanged. The new scene `DUNE_360_Cycles_Studio` has a linear 360° camera orbit, studio floor, key, fill, rim and rear lights. All 288 PNG frames were rendered with Cycles (CPU), 8 samples at 540 × 960, 24 fps. The 12-second H.264 MP4 was encoded from those actual frames with light noise reduction; the 270 × 480 GIF is a smaller 12 fps looping version. Both files were decoded successfully after export. This is the native scene and its actual render, not a proxy.

The earlier Python scripts are legacy proxy-development files; they are not required to open the delivered Blender scene.
