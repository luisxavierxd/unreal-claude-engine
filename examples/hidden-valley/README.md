# hidden-valley

The full script chain of the reference project. Run in the editor with `scripts/uepy.py` (Blender
scripts with `blender -b -P`), in order. Paths point at the original machine (`E:/Portfolio/...`,
`/Game/Lab/...`): change them before use.

| Step | Script | What |
|---|---|---|
| assets | `fetch_assets.py` (outside UE), `01_assets.py`, `gold_leaves.py` | Poly Haven downloads, HDRI import, golden leaf texture |
| level | `02_level.py`, `04_sky.py`, `05_world.py` | Map, cameras, physical sky, fog, post-process |
| terrain | `terrain_valley_blender.py` → `05b_terrain_swap.py` → `05c_collision_proxy.py` → `05d/05e` | Heightfield, versioned import, collision proxy, Nanite fallback/off |
| material | `05a_terrain_material.py` | Grass/rock/snow, triplanar rock, anti-tiling |
| water | `water_normal.py` (outside UE), `07_valley.py`, `07a_lake_material.py` | Ripple normal map, lake plane, Single Layer Water |
| foliage | `08a_nanite_foliage.py`, `08_pcg.py`, `09_forest.py`, `13_cull_trees.py`, `14_frame_tree.py` | PCG grass/flowers, 3000-tree forest, render culling, framing trees |
| shots | `shots.json`, `shot.py`, `12_ledge.py` | Per-shot sun/exposure/f-stop, rock ledge under a camera |
| render | `11_render.py`, `render.ps1`, `exr_preview.py` | Sequences + MRQ configs, out-of-process render, EXR preview |

Older experiments kept for reference: `03_meadow.py`, `06_foliage.py` (hand scattering before
PCG), `terrain_blender.py` (open terrain), `09c_restore_trees.py`.
