"""Final frame from the editor: pilot a camera and take a HighResShot. Run through uepy.py:

    python uepy.py -c "CAMERA='Station'; OUT='E:/renders/shot.png'; RES='2560x1440'
    exec(open(r'.../highres_shot.py', encoding='utf-8').read())"

Use it when the Movie Render Queue output differs from the viewport (seen with Megaplant Nanite
assemblies coming out as solid triangles in a -game render). It renders exactly the viewport, at any
resolution, with the camera's lens, focus distance, f-stop and exposure.
Game View is enabled so selection outlines and volume wireframes are not in the picture.
The file is written only when the editor window draws a frame: keep Unreal in front, or poll for the
file for a few minutes. Never assume it exists when this returns.
"""
import unreal

CAMERA = globals().get("CAMERA", "Station")
OUT = globals().get("OUT", "C:/temp/shot.png")
RES = globals().get("RES", "2560x1440")

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cam = next(a for a in eas.get_all_level_actors() if a.get_actor_label() == CAMERA)
eas.select_nothing()
les.pilot_level_actor(cam)
les.editor_set_game_view(True)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
unreal.SystemLibrary.execute_console_command(world, f"HighResShot {RES} filename={OUT}")
print("requested", OUT)
