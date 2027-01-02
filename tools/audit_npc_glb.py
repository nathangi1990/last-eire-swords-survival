"""Read-only GLB audit; run from repository root with Python 3."""
import json
import struct
import zipfile
from pathlib import Path

def inspect(data):
    magic, version, length = struct.unpack_from("<4sII", data)
    if magic != b"glTF" or version != 2 or length != len(data):
        raise ValueError("Invalid GLB header")
    size, kind = struct.unpack_from("<I4s", data, 12)
    if kind != b"JSON" or 20 + size > length:
        raise ValueError("Invalid JSON chunk")
    doc = json.loads(data[20:20+size])
    skins = doc.get("skins", [])
    nodes = doc.get("nodes", [])
    clips = doc.get("animations", [])
    issues = []
    for skin in skins:
        joints = skin.get("joints", [])
        if not joints or any(not 0 <= j < len(nodes) for j in joints):
            issues.append("Invalid skin joints")
    for node in nodes:
        if "skin" in node and "mesh" in node:
            for primitive in doc["meshes"][node["mesh"]]["primitives"]:
                if not {"JOINTS_0", "WEIGHTS_0"} <= primitive.get("attributes", {}).keys():
                    issues.append("Missing skin weights")
    return {"skins": len(skins), "joint_counts": [len(s.get("joints", [])) for s in skins],
            "animations": [a.get("name", "") for a in clips],
            "required_extensions": doc.get("extensionsRequired", []),
            "issues": issues}

def main():
    root = Path("assets/npcs")
    results = {}
    for path in sorted(root.rglob("*")):
        if path.suffix.lower() == ".glb":
            try:
                results[str(path)] = inspect(path.read_bytes())
            except Exception as exc:
                results[str(path)] = {"error": str(exc)}
        elif path.suffix.lower() == ".zip":
            with zipfile.ZipFile(path) as archive:
                for member in archive.namelist():
                    if member.lower().endswith(".glb"):
                        try:
                            results[str(path) + ":" + member] = inspect(archive.read(member))
                        except Exception as exc:
                            results[str(path) + ":" + member] = {"error": str(exc)}
    print(json.dumps(results, indent=2))
    return int(not results or any("error" in r or r.get("issues") for r in results.values()))

if __name__ == "__main__":
    raise SystemExit(main())
