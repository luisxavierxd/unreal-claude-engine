# Setup

Tested on Windows 10, UE 5.8.4 (Epic launcher), RTX 3060 12 GB, 32 GB RAM.

## Project (no C++ needed)

A `.uproject` written by hand is enough. Plugins that matter:

```json
{
  "FileVersion": 3, "EngineAssociation": "5.8",
  "Plugins": [
    { "Name": "ModelContextProtocol", "Enabled": true },
    { "Name": "ToolsetRegistry", "Enabled": true },
    { "Name": "AllToolsets", "Enabled": true },
    { "Name": "PythonScriptPlugin", "Enabled": true },
    { "Name": "EditorScriptingUtilities", "Enabled": true },
    { "Name": "MovieRenderPipeline", "Enabled": true },
    { "Name": "HDRIBackdrop", "Enabled": true },
    { "Name": "PCG", "Enabled": true },
    { "Name": "Fab", "Enabled": true }
  ]
}
```

`ModelContextProtocol` is Epic's own MCP server ("Unreal MCP", experimental, ships with 5.8).
`AllToolsets` exposes editor, PCG, Fab, Niagara… tools through it.

## Config/DefaultEditorPerProjectUserSettings.ini — MCP server

```ini
[/Script/ModelContextProtocolEngine.ModelContextProtocolSettings]
bAutoStartServer=True
ServerPortNumber=8100      ; default 8000 clashes with local web servers
ServerUrlPath=/mcp
```

Register it for the agent (Claude Code `.mcp.json` in the working folder):

```json
{ "mcpServers": { "unreal-mcp": { "type": "http", "url": "http://127.0.0.1:8100/mcp" } } }
```

MCP tools only load when a session starts. Until then (or always) use `scripts/ue_mcp.py`, which
speaks the protocol over HTTP directly.

## Config/DefaultEngine.ini — the settings that made it work

```ini
[/Script/Engine.RendererSettings]
r.Nanite.AllowAssemblies=1      ; Megaplants trees are Nanite assemblies: without this they don't build
r.Nanite.AllowVoxels=1          ; Megaplants use "Voxelize" shape preservation
r.Nanite.Foliage=1
r.GenerateMeshDistanceFields=True   ; Lumen needs them (restart + rebuild after enabling)
r.DynamicGlobalIlluminationMethod=1 ; Lumen
r.ReflectionMethod=1
r.Shadow.Virtual.Enable=1

[/Script/WindowsTargetPlatform.WindowsTargetSettings]
DefaultGraphicsRHI=DefaultGraphicsRHI_DX12
-D3D12TargetedShaderFormats=PCD3D_SM5
+D3D12TargetedShaderFormats=PCD3D_SM6   ; a blank project runs SM5: no Nanite, trees become triangle soup

[/Script/PythonScriptPlugin.PythonScriptPluginSettings]
bRemoteExecution=True

[/Script/EngineSettings.GameMapsSettings]
EditorStartupMap=/Game/Lab/Maps/Exterior.Exterior
GameDefaultMap=/Game/Lab/Maps/Exterior.Exterior

[SystemSettings]
r.Nanite.Streaming.StreamingPoolSize=1800   ; must be < the GPU's max allocation (2048 MB on a 3060) or it fatals
r.Nanite.Streaming.MaxPendingPages=512
r.Streaming.PoolSize=4096
```

## Windows

- **Page file.** "Ran out of memory … El archivo de paginación es demasiado pequeño" with RAM half
  free = commit limit, not RAM. Set a custom page file (e.g. 32768–65536 MB on C:) in
  `SystemPropertiesPerformance.exe` → Advanced → Virtual memory, then reboot.
- **First open** of a project compiles engine shaders: the window stays black for 10–40 min. Normal.
  `scripts/wait_editor.sh` blocks until remote Python answers.
- Launch: `UnrealEditor.exe "<project>.uproject" -nosplash`. Closing cleanly from a script often
  hangs on a save dialog: save with `EditorLoadingAndSavingUtils.save_dirty_packages(True, True)`,
  then `taskkill /F /IM UnrealEditor.exe`.
