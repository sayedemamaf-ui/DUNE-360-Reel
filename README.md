# DUNE — Desktop Privacy Panel / 360° Product Reel

**Status: prototype/proxy — not a production-validated render.** The source code builds an editable Blender turntable with three separate PET felt panels, a shallow U configuration, concealed textile flaps, a matte studio floor, four area lights and a 360° camera rig.

## Design constraints
- Exactly **three** modular panels, 450 × 500 × 15.5 mm each.
- Exterior grooved Zen/Dune pattern; plain interior; no exposed snaps or hinges.
- Full-height woven recycled-polyester flap with a receiving hook-and-loop edge. Hidden snaps are represented for technical reference.
- No bases in three-panel hero configuration.
- Simple, neutral studio background, broad warm key, fill, rim and back light.
- 12-second full turntable, 30 FPS, 360° linear camera rotation; 720 × 1280 portrait.

## IMPORTANT: authentic DXF is still required
The actual `dune pattern.dxf` was **not available** in the build environment when this repository version was prepared. The Python builder uses temporary illustrative pattern guide curves unless `assets/pattern.json` is supplied. This preview is **not a match to the original DXF** and its thin curve guide objects are **not** a verified CNC-subtractive groove. To make the exact geometry, import the user's DXF and reconstruct negative channels from the closed regions/HATCH; do not assume all closed splines are groove centerlines. An editable 3D object is not evidence that the material or fastening mechanism will perform in real life.

## Build locally
Install Blender 4.x and Python with `ezdxf` (only needed for DXF conversion). Save the original file as `assets/dune pattern.dxf`.

```bash
python -m pip install ezdxf
python prepare_pattern.py "assets/dune pattern.dxf"
blender -b -t 4 --python build_blender.py
```

The `.blend` will be written into `output/DUNE_360_Turntable.blend` **on a machine where Blender is installed and the script succeeds**. It is not included as a pre-rendered or pre-verified artifact in this repository. To render all 360 frames, set `DUNE_RENDER_ANIMATION=1` in the Blender process environment and run the builder. Use FFmpeg to encode output (after rendering):

```bash
ffmpeg -framerate 30 -i output/frames/dune_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 20 output/DUNE_360_FINAL.mp4
```

For the first frame, set `DUNE_RENDER_STILL=1`.

## Notes
- `prepare_pattern.py` extracts and normalizes source DXF splines to JSON. It **does not** automatically solve groove topology, machining depth, or seamless tangent alignment.
- The mechanism is a visual design study. Flexible flap geometry, press stud retention, material thickness, U-shape stability and fold clearances must be physically tested.
- An optional standalone base must be designed and tested separately if using one module alone.
- The project's `build_blender.py` is intended as a repeatable starting point; verify it against your Blender version and correct any Python API changes.
- The user-facing MP4/GIF preview (when present) is a simplified off-Blender proxy if Blender render hardware was unavailable. Do not mistake it for an exact Blender render.