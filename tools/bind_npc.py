"""blender -b --python-exit-code 1 --python tools/bind_npc.py -- input.glb landmarks.json output.glb
Landmarks: array of {name, head:[x,y,z], tail:[x,y,z], parent:null|string}.
Coordinates are Blender world space after glTF import. Review each model before binding.
"""
import bpy
import json
import sys
from pathlib import Path

def main():
    source, landmarks, output = map(Path, sys.argv[sys.argv.index("--")+1:])
    if source.resolve() == output.resolve() or output.exists():
        raise ValueError("Output must be a new file")
    spec = json.loads(landmarks.read_text())
    names = {b["name"] for b in spec}
    if len(names) != len(spec) or not spec:
        raise ValueError("Invalid joint names")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source.resolve()))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes or any(o.type == "ARMATURE" for o in bpy.context.scene.objects):
        raise ValueError("Expected unrigged mesh")
    for mesh in meshes:
        world = mesh.matrix_world.copy()
        mesh.parent = None
        mesh.matrix_world = world
    arm = bpy.data.armatures.new("NPC Skeleton")
    rig = bpy.data.objects.new("NPC Rig", arm)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for entry in spec:
        bone = arm.edit_bones.new(entry["name"])
        bone.head, bone.tail = entry["head"], entry["tail"]
        if bone.length < 0.00001:
            raise ValueError("Zero length bone")
    for entry in spec:
        if entry.get("parent"):
            arm.edit_bones[entry["name"]].parent = arm.edit_bones[entry["parent"]]
    bpy.ops.object.mode_set(mode="OBJECT")
    for mesh in meshes:
        mesh.select_set(True)
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    for mesh in meshes:
        valid = {g.index for g in mesh.vertex_groups if g.name in names}
        if not any(m.type == "ARMATURE" and m.object == rig for m in mesh.modifiers):
            raise ValueError("Missing armature modifier: "+mesh.name)
        if any(not any(g.group in valid and g.weight > 0 for g in v.groups) for v in mesh.data.vertices):
            raise ValueError("Unweighted vertices: "+mesh.name)
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(output.resolve()), export_format="GLB")
if __name__ == "__main__":
    main()
