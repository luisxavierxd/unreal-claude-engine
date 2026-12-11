# Troubleshooting: symptom → cause → fix

| Symptom | Cause | Fix |
|---|---|---|
| Editor window black for a long time on first open | Engine shader compile | Wait (10–40 min); `wait_editor.sh` |
| `uepy.py` says NO EDITOR NODE | Editor loading, building meshes, or closed | Poll; don't send more work |
| Trees = triangle soup / no canopy | Project on SM5, or assemblies/voxels disabled | DX12 + SM6, `r.Nanite.AllowAssemblies=1`, `AllowVoxels=1`, restart |
| Leaves render as big solid triangles | Shape Preservation changed to Preserve Area; or giant tree scale near lens; or `-game` render path | Restore Voxelize; scale-1 tree near lens; HighResShot |
| Some trees missing in render, different each time | Object-space skinning buffer full (thousands of animated trees) | Hide trees outside the frustum for the render |
| Mountains faceted / low-poly in render | Coarse detail in heightfield (6 octaves) + Nanite terrain stuck at root pages | 9 octaves + fine breakup; terrain Nanite off; flush streaming + long warm-up |
| Reflections/fog look faceted | Lumen uses the Nanite fallback (auto ~15 k verts) | Fallback 25 % (`05d`) or Nanite off |
| Rock texture visibly tiles far away | One texture scale | Two world sizes blended by distance + macro noise |
| Water like a mirror / plastic | Opaque, roughness ~0, no normals | Single Layer Water + panning ripple normals |
| Grass floating or buried | Collision from Nanite fallback | Collision proxy mesh; regenerate PCG |
| PCG: points all on a box / nothing | Volume collision / too many points / extents | Volume collision off / partition / smaller extents |
| Plants visible through the lake | Seeded below waterline | Attribute filter `$Position.Z ≥ water+25` |
| Stray puddles in the meadow | Terrain dips below water level | Clamp heights outside the lake |
| Render black, then blown | Physical camera exposure (f/16) / viewing linear EXR raw | Viewport-equivalent f/ISO/shutter; ACES preview |
| Semi-transparent ghost leaves | Temporal AA samples + wind | Spatial samples |
| Fatal: streaming pool must be smaller than largest allocation | Nanite pool > GPU max alloc (2048 MB on 3060) | Pool ≤ 1800 |
| Ran out of memory, page file too small (RAM free) | Commit limit; MRQ in-editor duplicates world | Bigger page file + reboot; render out of process |
| Gold tint gives lime / texture renders black | Tint on green texture / non-VT texture in VT sampler | Recolour texture; copy VT settings |
| Import "succeeded" but asset missing | Backslash escapes (`\t`) in a raw path string | Forward slashes |
| "ForceDeleteObject failed … package potentially corrupt" | Deleted an asset still referenced | Version names; clear-and-rebuild in place |
| HDRI rotation does nothing | Backdrop actor is Static | Set root mobility Movable |
| Orange vertical line in screenshots | Editor selection outline | Game view + select nothing |
