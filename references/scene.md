# Terrain, water, sky, light

## Terrain from Blender (Python has no Landscape API)

Generate a heightfield grid in Blender headless and export FBX (`examples/hidden-valley/terrain_valley_blender.py`):
`blender -b -P terrain_valley_blender.py -- --res 2048`. Pieces that mattered:
- Ridged multifractal for ranges with **9 octaves** plus a small high-frequency breakup on the
  rock only. With 6 octaves the finest crease was ~27 m and every face between creases was flat:
  it reads as low-poly from any distance.
- Shape helpers: `smooth(a, b, x)` to blend zones (shore, floor, slopes, ring of mountains).
- Lake basin with an **irregular shoreline**: radius modulated by angular noise plus a gaussian
  bay and cove. A fixed radius gives a perfect circle.
- Clamp every point outside the lake above the waterline, or stray puddles appear in the meadow.
- Unreal Y = Blender −Y after the FBX axis swap (remember when sampling heights for a camera).

Importing: new name per version (`SM_Terrain_v4`) and swap the actor's mesh. For a still render,
**disable Nanite on the terrain** (8 M triangles draw fine on a 3060): with thousands of Nanite
trees competing for streaming, a Nanite terrain stays at coarse root pages in renders (90 m facets).

## Collision proxy (needed for PCG and any line trace)

Nanite meshes bake collision from their simplified fallback, metres off the visible surface.
PCG grass then floats or is buried. Fix: a separate non-Nanite collision mesh of the same terrain
(1024–2048 grid), visible but drawn in no pass (`render_in_main_pass=False`,
`render_in_depth_pass=False` — hidden components are skipped by PCG ray hits), and turn collision
off on the visible terrain (`examples/hidden-valley/05c_collision_proxy.py`).

## Terrain material (05a)

Built node by node with `MaterialEditingLibrary`: grass colours by noise, rock on slopes
(`VertexNormalWS.z` → smoothstep), snow above a height. Rock = photo texture with
`WorldAlignedTexture`/`WorldAlignedNormal` (triplanar, no stretching on cliffs). Anti-tiling:
the same texture at two world sizes (18 m near, 110 m far) blended by `PixelDepth`, times a
macro noise of a few hundred metres. Keep the two grass greens close: from the air a strong
contrast reads as blotches.

## Water (07a) — Single Layer Water

Opaque "mirror" water came from a near-zero roughness opaque material. What looks like water:
- Shading model `MSM_SINGLE_LAYER_WATER`, base colour black, `SingleLayerWaterMaterialOutput`
  with absorption (reds die first: 0.45, 0.12, 0.08) and a faint teal scattering.
- Normal = 3 panning layers of a seamless ripple normal map (spectral noise, `water_normal.py`)
  at 26 m / 9 m / 3 m with different speeds, added and normalized, flattened with distance.
- Nothing scattered below the waterline (+25 cm): opaque or not, grass tips poke through.

## Sky and light (05)

`SkyAtmosphere` + `VolumetricCloud` + movable `SkyLight` (real-time capture) +
`ExponentialHeightFog` with volumetric fog + movable `DirectionalLight` (atmosphere sun).
HDRI Backdrop works for quick looks, but the photo's ground never matches 3D foreground; a full
3D terrain under a physical sky looks coherent. Per-shot sun direction/exposure live in
`shots.json`; a shot's sun goes behind the camera for front light, behind the subject for rays.
Volumetric fog shafts: density ~0.004–0.006, scattering distribution 0.6–0.85, sun
`volumetric_scattering_intensity` 1.5–3. Higher = a white wall.

## Exposure (the black/blown render)

Cine cameras expose physically (f-stop, ISO, shutter). Viewport ≈ f/4, ISO 100, 1/60. A camera at
f/16 renders ~4 stops darker than what you approved in the viewport. Either match those values on
the camera, or keep ISO ∝ f-number² when changing aperture. EXR output is linear and untonemapped:
view it through an ACES curve (`scripts/exr_preview.py`), not by clipping.
