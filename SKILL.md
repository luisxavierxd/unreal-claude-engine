---
name: unreal-claude-engine
description: Drive Unreal Engine 5.8 from an AI coding agent to build and render pre-rendered scenes (landscapes, foliage, water, skies) for websites and 2.5D experiences. Covers the built-in Unreal MCP server and remote Python, installing Fab/Megascans content by script, procedural terrain and PCG scattering, Megaplants/Nanite foliage, Single Layer Water, lighting/exposure, and getting a final frame out (Movie Render Queue or editor HighResShot) without running out of memory. Use when asked to build, edit, light or render a scene in Unreal, automate the editor, install Fab assets, scatter foliage with PCG, or troubleshoot Nanite/Lumen/render artifacts. Triggers: Unreal, UE5, UE 5.8, Unreal MCP, remote execution, Python in Unreal, Fab, Megascans, Megaplants, Nanite, Lumen, PCG, foliage, landscape, terrain, Movie Render Queue, MRQ, HighResShot, render, EXR, depth pass, lago, bosque, render de escena.
version: 0.1.0
author: Luis Xavier García Pimentel Ascencio
---

# unreal-claude-engine

How to have an agent build a scene in Unreal Engine 5.8 and get a usable frame out of it, learned
the hard way on a real project (a hidden valley: generated terrain, lake, a 3000-tree golden forest,
PCG grass, two fixed shots for a portfolio site). The agent never clicks: it talks to the editor
through **remote Python** (to build) and the **Unreal MCP server** (to look, and to use Fab).

Read the reference that matches the task before acting:

| Task | Read |
|---|---|
| First setup: project, plugins, MCP, remote Python, config | `references/setup.md` |
| Talking to the editor: MCP toolsets, Python API idioms, waiting | `references/editor-control.md` |
| Getting assets: Fab/Megascans, Poly Haven, HDRIs | `references/assets-fab.md` |
| Terrain, lake/water, sky, light, exposure | `references/scene.md` |
| Foliage: PCG scattering, Megaplants trees, Nanite foliage | `references/foliage.md` |
| Final frames: MRQ outside the editor, HighResShot, depth, EXR | `references/rendering.md` |
| Something looks wrong | `references/troubleshooting.md` (symptom → cause → fix) |

`examples/hidden-valley/` is the full numbered script chain of that project (`01_…` to `14_…`),
meant as working templates, not a library: copy, rename paths, run in order.

## Rules that save hours

1. **Look before you claim.** After every change, capture the viewport from the shot's pose
   (`scripts/ue_mcp.py capture …`) and read the image. Unreal changes fail silently all the time:
   an import that never happened, a material that didn't recompile, a mesh still building.
2. **Build with scripts, idempotent, in order.** One script per step (assets → level → terrain →
   material → water → foliage → cameras → render prep), each safe to re-run. Rebuilding beats
   patching by hand, and the chain documents itself.
3. **Never delete an asset that is in use.** `delete_asset` on a referenced mesh/material/graph
   leaves a corrupt package. Import new versions under a new name (`SM_Terrain_v4`) and swap the
   reference, or clear-and-rebuild in place (materials: `delete_all_material_expressions`;
   PCG graphs: remove nodes one by one).
4. **Everything async must be awaited.** Interchange imports, Nanite builds, shader compiles,
   PCG generation, HighResShot, MRQ. Poll for the result (asset exists, instance count > 0, file on
   disk, log line) instead of sleeping a fixed time.
5. **Hand-placed things are intentional.** If the user placed a camera inside a tree or a floor
   under the lens, don't "fix" it. Ask before removing anything near a camera.
6. **Measure, don't guess.** Mesh bounds before scaling, ground height by line trace before placing,
   depth pass to know how far leaves are from the lens, log grep before blaming a setting.
7. **The editor viewport is not the render.** Different LODs, streaming, exposure and AA. Always
   check a real render (or a HighResShot) before showing anything as final.

## Minimal loop

```bash
# editor running with the project (see setup.md); from scripts/:
python uepy.py -c "import unreal; print(unreal.SystemLibrary.get_engine_version())"
python uepy.py ../examples/hidden-valley/02_level.py          # build a step
python ue_mcp.py capture -34800 0 135 2 0 view.png             # look at it
python uepy.py -c "CAMERA='Station'; OUT='E:/out/shot.png'
exec(open(r'highres_shot.py', encoding='utf-8').read())"       # final frame from the editor
```
