# Render one prepared shot outside the editor, in its own -game process (an MRQ render inside the
# editor duplicates the world and ran a 32 GB machine out of commit memory).
# Prepare first with examples/hidden-valley/11_render.py (Level Sequence SEQ_<Shot> + config CFG_<Shot>).
#
#   $env:UE_ROOT="F:\EpicGames\Ark\UE_5.8"; $env:UE_PROJECT="E:\proj\My.uproject"
#   powershell -File render.ps1 -Shot shore -Map /Game/Maps/Main
param([string]$Shot = "main", [string]$Map = "/Game/Maps/Main", [int]$NearClip = 0)
$ue = Join-Path $env:UE_ROOT "Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$exec = if ($NearClip -gt 0) { "-ExecCmds=r.SetNearClipPlane $NearClip" } else { "" }
# The Nanite streaming pool must stay under the GPU's max single allocation (2048 MB on an RTX 3060).
& $ue $env:UE_PROJECT $Map -game "-LevelSequence=/Game/Lab/Sequences/SEQ_$Shot" `
  "-MoviePipelineConfig=/Game/Lab/Render/CFG_$Shot" -windowed -ResX=1280 -ResY=720 `
  -NoLoadingScreen -nosplash -log `
  "-dpcvars=r.Nanite.Streaming.StreamingPoolSize=1800,r.Nanite.Streaming.MaxPendingPages=512,r.Streaming.PoolSize=4096" `
  "-abslog=$env:TEMP\render_$Shot.log" $exec
exit $LASTEXITCODE
