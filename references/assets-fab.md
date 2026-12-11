# Assets

## Fab, by script (scripts/fab.py)

- Search works signed out; install needs a Fab session: `fab.py signin` opens Epic login in the
  browser, then check with `SearchFabMyLibrary`.
- Free content installs without adding it to the library first.
- `installOptions` decide the call: `unreal-engine` packs need `engineVersion` +
  `distributionMethod` (a UE_5.4 pack installs fine into 5.8); Megascans come as `gltf` and reply
  `choose-file` → pick the `*_ue_high.zip` fileId and call again.
- Imports are async; Megascans land in `/Game/Fab/Megascans/Plants/<Name>_<id>/High/...`.

What worked for a meadow/forest (all free):
- Grass: Megascans "Grass Clumps", "Tundra Grass" (dense base), "Wild Grass" (loose blades),
  "Rough Meadow Grass" (tall, 1.2–1.7 m — far only, it reads as dry stalks up close).
- Flowers: "temperate Vegetation: Meadow Flowers" (Project Nature, 96 meshes + foliage types).
- Trees: "Megaplants: Rowan Tree", "Megaplants: Common Dandelion" (Nanite assemblies with wind).

Measure every mesh before scattering: `get_bounding_box()`. Sizes vary 10× between packs.

## Poly Haven (CC0), by API

`https://api.polyhaven.com/files/<asset>` → URLs per resolution/format. Used for HDRIs
(`alps_field`, `champagne_castle_1`), rock textures (`rock_face_03` diff / nor_gl / rough) and
Blender-side models. HDRIs: preview at `cdn.polyhaven.com/asset_img/primary/<id>.png?height=360`
before downloading 100 MB at 8k — check for buildings/roads in the part the camera will see.

## Recolouring an asset (e.g. golden leaves)

Material tints over a green texture only reach lime. Export the texture
(`AssetExportTask`), recolour outside (numpy: keep luminance and alpha, change only leaf/berry
pixels by hue mask), re-import, and **match the original texture's settings**: Megaplants
textures are Virtual Texture streamed — a plain texture in a VT sampler renders black. Copy
`virtual_texture_streaming`, `srgb`, `compression_settings` from the original. The tree's canopy
is drawn by its twig sub-meshes, which reference the pack's material instance directly: change the
texture on that instance (in your project copy), not only on an override.
