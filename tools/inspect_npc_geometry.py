import bpy
import json
import tempfile
import zipfile
from pathlib import Path
from mathutils import Vector

def inspect(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path.resolve()))
    meshes = []
    rigs = []
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            corners = [obj.matrix_world @ Vector(v) for v in obj.bound_box]
            meshes.append({"name": obj.name, "vertices": len(obj.data.vertices),
                "min": [min(v[i] for v in corners) for i in range(3)],
                "max": [max(v[i] for v in corners) for i in range(3)]})
        elif obj.type == "ARMATURE":
            rigs.append({"name": obj.name, "bones": [
                {"name": b.name, "head": list(obj.matrix_world @ b.head_local),
                 "tail": list(obj.matrix_world @ b.tail_local),
                 "parent": b.parent.name if b.parent else None}
                for b in obj.data.bones]})
    return {"meshes": meshes, "rigs": rigs, "actions": [a.name for a in bpy.data.actions]}

results = {}
def record(key, path):
    try:
        results[key] = inspect(path)
    except Exception as exc:
        results[key] = {"error": str(exc)}

for path in sorted(Path("assets/npcs").rglob("*")):
    if path.suffix.lower() == ".glb":
        record(str(path), path)
    elif path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as archive, tempfile.TemporaryDirectory() as temp:
            for member in archive.namelist():
                if member.lower().endswith(".glb"):
                    local = Path(temp) / "model.glb"
                    local.write_bytes(archive.read(member))
                    record(str(path)+":"+member, local)
Path("npc-geometry.json").write_text(json.dumps(results, indent=2))
if not results:
    raise RuntimeError("No NPC models located")

errors = [key for key, value in results.items() if "error" in value]
if errors:
    raise RuntimeError("NPC import failures: " + ", ".join(errors))
