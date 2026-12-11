# Getting a final frame out

Two routes. Try MRQ first; if the render doesn't match the viewport, use HighResShot.

## A. Movie Render Queue, outside the editor (11_render.py + scripts/render.ps1)

Rendering MRQ **inside** the editor (PIE executor) duplicates the world and crashed a 32 GB machine.
Prepare assets in the editor, close it, render in a separate `-game` process:

1. `11_render.py` (in the editor) creates per shot a `LevelSequence` (camera cut to the shot's
   CineCameraActor; sun transform held via a 3D transform track: channel order is
   Location XYZ, Rotation X=roll Y=pitch Z=yaw, Scale XYZ) and a `MoviePipelinePrimaryConfig`:
   - Output setting (dir, resolution, `{render_pass}.{frame_number}`), EXR output.
   - Deferred pass + post-process pass `MovieRenderQueue_WorldDepth` → depth in the same
     multilayer EXR (layer `FinalImageMovieRenderQueue_WorldDepth`, cm).
   - AA: **spatial** samples (8), temporal 1. Temporal samples advance time: wind moves the
     leaves between samples and each leaf becomes a semi-transparent ghost.
   - Warm-up 400 engine frames + Game Override `flush_streaming_managers`, `flush_grass_streaming`
     (otherwise Nanite/textures are still streaming in: faceted mountains).
   - CVars: view distance ×4, `r.Nanite.MaxPixelsPerEdge 0.5`, volumetric fog grid 4 px / 128 Z.
2. Save, close the editor, run `render.ps1 -Shot <name>`. ~70 s per 2560×1440 still.
3. The output file comes out named `.0000.exr` (empty render pass token): rename it.

## B. HighResShot from the editor (scripts/highres_shot.py)

Exactly what the viewport shows, through the camera's lens/focus/exposure, at any resolution.
Used for the final shot when the `-game` render showed Megaplant leaves as solid triangles while
the editor showed them correctly. Steps: pilot the camera, game view on (no orange selection
outlines), select nothing, `HighResShot 2560x1440 filename=…`. The file appears only when the
editor draws a frame: with the window in the background it took 2–3 min. Poll for the file.
For a depth pass add `bDumpBuffers` and enable buffer visualization dumping, or render depth via MRQ.

## Depth of field for "inside the tree" shots

Manual focus on the near leaves, not the scene: the near leaves sat at 40–70 cm. Focus 40 cm at
f/8 = sharp leaves, softly blurred lake (good under page content). Measure distances from the
depth layer of an MRQ render (median of a 10×10 patch on the leaf).

## Near clip

`r.SetNearClipPlane` via `-ExecCmds` was not applied by MRQ (10 renders, 5–50 cm, identical).
The camera's own `override_custom_near_clipping_plane` + `custom_near_clipping_plane` is the
reliable knob — but measure first: the "too close" leaves were 1.4–3.7 m away, far beyond any clip
that wouldn't also remove the canopy you want.

## Viewing EXR

`python exr_preview.py in.exr out.png [width] [ev]`: ACES (Narkowicz) + sRGB. Mean linear value
~0.15–0.25 for a normally exposed daylight scene; ~0.003 = black (exposure), >1 = blown.
