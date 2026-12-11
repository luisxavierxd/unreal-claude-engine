# Foliage

## PCG instead of hand scattering (08_pcg.py)

Graph built from Python (`add_node_of_type`, `add_edge`), one per layer, run in a `PCGVolume`:

```
Input ─► Surface Sampler (Bounding Shape)          World Ray Hit ─► Surface Sampler (Surface)
      ─► Normal To Density ─► Density Noise ─► Density Filter (slope)
      ─► Transform Points (yaw 0–360, uniform scale) ─► Attribute Filter Range ($Position.Z ≥ water+25)
      ─► Static Mesh Spawner (weighted entries) ─► Output
```

Gotchas, each one cost a debugging round:
- **Point extents cap density.** Surface Sampler places at most one point per cell and the cell
  can't be smaller than `point_extents` (50 cm default = 1 pt/m²). For dense grass set extents
  ~12 cm.
- **PCGVolume collision**: the volume's brush blocks World Ray Hit, so everything lands on the box.
  `set_actor_enable_collision(False)` on the volume.
- **Too many points in one volume** (~2 M+) → generates nothing, silently. Lower density or set
  `is_partitioned` for big volumes.
- Graph in use by a volume can't be deleted: clear nodes and rebuild in place.
- Rebuild order matters: terrain → collision proxy → PCG. Regenerate both volumes after any
  terrain change (`cleanup(True)` then `generate(True)`); a run interrupted by another may stop
  half done.
- Enable Nanite on grass/flower meshes (`08a_nanite_foliage.py`) before going to millions.
- Bake a clearing around a camera by removing instances from the volume's ISMs after generation.

## Megaplants trees (Nanite assemblies)

Skeletal meshes with procedural wind, built from twig sub-meshes. Requirements and traps:
- Project must allow assemblies and voxels (setup.md) and run SM6. Without: "Failed to build
  Nanite Assembly…", trees render as a triangle proxy.
- Keep **Shape Preservation = Voxelize** (as authored). Switching to Preserve Area turns each leaf
  into a solid enlarged triangle when simplified.
- Scale: the Rowan is ~10 m at scale 1. A forest at scale ×3 looks grand from afar, but near the
  lens each leaf is >1 m and fills the frame. For a camera inside a canopy use a tree at scale 1
  next to the lens and keep giants for the background (`14_frame_tree.py`).
- ~3000 animated trees overflow the object-space skinning buffer ("Object-space skinning buffer
  reached max capacity") and the renderer drops trees at random each frame — sometimes the one
  wrapping your camera. Hide trees outside the shot's frustum for the render
  (`set_actor_hidden_in_game`, `13_cull_trees.py`).
- Placement: trace the collision proxy, reject steep normals (z < 0.8), water and its shore, and
  keep a minimum spacing; value noise for groves and clearings.
- Removing berries etc.: they are separate twig assets referenced by the assembly; consolidating
  them onto leaf-only twigs edits the pack — confirm with the user first.
