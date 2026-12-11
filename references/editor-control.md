# Controlling the editor

Two channels, used together:

| Channel | Good for | Script |
|---|---|---|
| Remote Python (PythonScriptPlugin) | building: spawn, import, materials, PCG graphs, save | `scripts/uepy.py` |
| Unreal MCP (HTTP, port 8100) | looking (viewport capture), Fab, PCG execute/inspect, cvars | `scripts/ue_mcp.py` |

## MCP shape

Top level has only three tools: `list_toolsets`, `describe_toolset`, `call_tool`.
`call_tool` takes `toolset_name` + **short** `tool_name` (`"CaptureViewport"`, not
`"EditorToolset.EditorAppToolset.CaptureViewport"` → "Unknown tool").
Responses wrap JSON inside a `returnValue` string and contain raw control characters: parse with
`json.loads(..., strict=False)`.

Most useful toolsets:
- `EditorToolset.EditorAppToolset`: `CaptureViewport` (pose + `annotations` — required, no default),
  `SetCameraTransform`, `SearchCVars`, `FocusOnActors`, `GetVisibleActors`.
- `FabToolset.FabToolset`: search / library / install (see assets-fab.md).
- `PCGToolset.PCGToolset`: `ListNativeNodes` (pass `bCommonOnly:false` for all 206; names are
  localized to the editor language), `GetNativeNodeSchema`, `ExecuteGraphInstance` (returns issues).

## Python idioms that work in 5.8

```python
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
A = {a.get_actor_label(): a for a in eas.get_all_level_actors()}      # address actors by label

# Rotator: always keywords. Positional order is (roll, pitch, yaw), easy to get wrong.
unreal.Rotator(roll=0, pitch=-8, yaw=32)

# Ground height: line trace, ignore water/volumes; returns HitResult -> to_tuple()[4]=location, [6]=normal
h = unreal.SystemLibrary.line_trace_single_for_objects(world, top, bottom,
        [unreal.ObjectTypeQuery.ECC_WORLD_STATIC], True, ignore_actors, unreal.DrawDebugTrace.NONE, True)

# Import (Interchange is async in 5.8): poll until load_asset returns something
t = unreal.AssetImportTask(); t.filename = "E:/x/file.fbx"   # forward slashes: avoid \t in raw strings
t.destination_path = "/Game/Lab/Terrain"; t.automated = True; t.save = True
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])

# Static mesh Nanite settings: go through the subsystem, or the mesh is not rebuilt
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
ns = mesh.get_editor_property("nanite_settings"); ns.enabled = True
sms.set_nanite_settings(mesh, ns, apply_changes=True)

# Pilot a camera, game view (no outlines), screenshot at any resolution
les.pilot_level_actor(cam); les.editor_set_game_view(True)
unreal.SystemLibrary.execute_console_command(world, "HighResShot 2560x1440 filename=E:/out/a.png")
```

Things that are missing or renamed: no Landscape creation API in Python (generate a mesh in
Blender instead, see scene.md); `ParticleSettings.show_emitter` doesn't exist; `Actor` has no
`rerun_construction_scripts`; `MaterialExpressionBlendAngleCorrectedNormals` is a material
function, not an expression (Add + Normalize instead); `PCGGraph.remove_nodes()` takes no args
(loop `remove_node`).

## Waiting

The editor stops answering remote Python while it builds meshes/compiles; `uepy.py` exits 1 with
"NO EDITOR NODE". Wait loops should poll a condition: instance counts (`get_instance_count`),
`does_asset_exist`, a file on disk, or "nothing building" in the log
(`grep -c 'Built Skeletal|Building|Compil'` on the last 150 lines).
