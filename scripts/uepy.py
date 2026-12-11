"""Run Python inside the live Unreal Editor via PythonScriptPlugin remote execution.
Enable it: DefaultEngine.ini -> [/Script/PythonScriptPlugin.PythonScriptPluginSettings] bRemoteExecution=True

    python uepy.py script.py
    python uepy.py -c "import unreal; print(unreal.SystemLibrary.get_engine_version())"

Pass variables to a script by prepending them:
    python uepy.py -c "SHOT='a'
    exec(open(r'C:/path/script.py', encoding='utf-8').read())"

Env: UE_ROOT (engine folder, default F:/EpicGames/Ark/UE_5.8) to find remote_execution.py.
Exit codes: 0 ok, 1 no editor (closed, loading, or busy building meshes), 2 script raised.
"""
import os, sys, time

ue = os.environ.get("UE_ROOT", r"F:\EpicGames\Ark\UE_5.8")
sys.path.insert(0, os.path.join(ue, r"Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python"))
import remote_execution as rex  # noqa: E402

code = sys.argv[2] if sys.argv[1] == "-c" else open(sys.argv[1], encoding="utf-8").read()
r = rex.RemoteExecution()
r.start()
for _ in range(50):
    if r.remote_nodes:
        break
    time.sleep(0.2)
if not r.remote_nodes:
    print("NO EDITOR NODE")
    r.stop()
    sys.exit(1)
r.open_command_connection(r.remote_nodes[0]["node_id"])
res = r.run_command(code, unattended=True, exec_mode=rex.MODE_EXEC_FILE)
for o in res.get("output", []):
    print(o.get("output", "").rstrip())
if not res.get("success"):
    print("FAILED:", res.get("result"))
r.stop()
sys.exit(0 if res.get("success") else 2)
