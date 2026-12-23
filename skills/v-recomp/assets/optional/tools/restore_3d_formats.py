"""Rebuild FBX, OBJ, USDZ, STL and .blend from an archived GLB, then check the result.

Runs inside Blender, without a window (tested with 5.3.1). The order of the options matters:

    blender -b --factory-startup --python-exit-code 1 -P restore_3d_formats.py -- <model folder> [--out <folder>] [--textures <name>]

<model folder> holds one or more .glb files and, if available, `original-textures/` with the
lossless PNG files. The colour texture found there replaces the one in the GLB, which may be a
JPEG; --textures gives another folder name. The original files are only read. Results go to `<model folder>/restored/` unless --out
says otherwise. Exit code: 0 all checks passed, 1 something is wrong, 2 wrong arguments.

3MF is not produced: open the OBJ or STL in a slicer and save it from there.
"""

import argparse
import math
import os
import shutil
import sys
import zipfile

import bpy

FPS = 30
OTHER_MAPS = ("_normal", "_metallic", "_roughness", "_metallic_roughness", "_emission", "_emissive")


def parse_args():
    parser = argparse.ArgumentParser(prog="restore_3d_formats.py")
    parser.add_argument("model", help="folder with the .glb files")
    parser.add_argument("--out", help="where to write (default: <model>/restored)")
    parser.add_argument("--textures", default="original-textures", help="name of the folder with the PNG files")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    model = os.path.abspath(args.model)
    return model, os.path.abspath(args.out or os.path.join(model, "restored")), os.path.join(model, args.textures)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Meshy animates at 30 fps. At Blender's default 24 the exporters would cut the last frame.
    bpy.context.scene.render.fps = FPS


def cover_animation():
    """Make the exporters write every frame.

    The FBX exporter truncates the end of an action, and glTF times arrive as 18.99999. The USD
    exporter writes the scene's range, which starts at 1 while glTF clips start at 0.
    """
    for action in bpy.data.actions:
        start, end = action.frame_range
        action.use_frame_range = True
        action.frame_start, action.frame_end = round(start), max(round(end), math.ceil(end - 0.01))
    if bpy.data.actions:
        scene = bpy.context.scene
        scene.frame_start = int(min(a.frame_start for a in bpy.data.actions))
        scene.frame_end = int(max(a.frame_end for a in bpy.data.actions))


def armatures():
    return [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]


def bone_shapes():
    return {b.custom_shape for a in armatures() for b in a.pose.bones if b.custom_shape}


def remove_bone_shapes():
    """The glTF importer adds a small sphere to draw bones. It is not part of the model."""
    shapes = bone_shapes()
    for armature in armatures():
        for bone in armature.pose.bones:
            bone.custom_shape = None
    for shape in shapes:
        bpy.data.objects.remove(shape, do_unlink=True)


def measure():
    """Triangles, bones, and length in seconds of the longest animation."""
    graph = bpy.context.evaluated_depsgraph_get()
    shapes = bone_shapes()
    triangles = 0
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH" and obj not in shapes:
            evaluated = obj.evaluated_get(graph)
            mesh = evaluated.to_mesh()
            mesh.calc_loop_triangles()
            triangles += len(mesh.loop_triangles)
            evaluated.to_mesh_clear()
    render = bpy.context.scene.render
    frames = max((a.frame_range[1] - a.frame_range[0] for a in bpy.data.actions), default=0)
    return {
        "triangles": triangles,
        "bones": sum(len(a.data.bones) for a in armatures()),
        "seconds": frames * render.fps_base / render.fps,
    }


def use_lossless_colour(folder):
    """Swap the colour texture for the archived PNG, only when there is no doubt about which one."""
    if not os.path.isdir(folder):
        print(f"NOTE: {folder} not found, keeping the textures inside the GLB")
        return
    found = [f for f in sorted(os.listdir(folder))
             if f.lower().endswith(".png") and not f.lower()[:-4].endswith(OTHER_MAPS)]
    if len(found) != 1 or len(bpy.data.materials) != 1:
        print(f"NOTE: {len(found)} colour textures for {len(bpy.data.materials)} materials,"
              " keeping the ones inside the GLB")
        return
    tree = bpy.data.materials[0].node_tree
    for node in tree.nodes if tree else ():
        if node.type == "BSDF_PRINCIPLED":
            links = node.inputs["Base Color"].links
            if links and links[0].from_node.type == "TEX_IMAGE":
                links[0].from_node.image = bpy.data.images.load(os.path.join(folder, found[0]))
                print(f"colour texture: {found[0]}")


def write_packed_images(folder):
    """path_mode='COPY' skips images packed in the GLB, so put them on disk first."""
    os.makedirs(folder, exist_ok=True)
    for index, image in enumerate(bpy.data.images):
        if image.packed_file is None:
            continue
        extension = ".jpg" if image.file_format == "JPEG" else ".png"
        name = "".join(c if c.isalnum() or c in "-_" else "_" for c in image.name)
        path = os.path.join(folder, f"{name}_{index}{extension}")
        with open(path, "wb") as f:
            f.write(image.packed_file.data)
        image.filepath = path
        image.unpack(method="REMOVE")


def zip_folder(folder, archive):
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(folder):
            for name in files:
                path = os.path.join(root, name)
                z.write(path, os.path.relpath(path, os.path.dirname(folder)))


def same(expected, found, skeleton):
    if expected["triangles"] != found["triangles"]:
        return False
    return not skeleton or (expected["bones"] == found["bones"]
                            and abs(expected["seconds"] - found["seconds"]) < 0.5 / FPS)


def restore(glb, source, textures, out, work):
    name = os.path.splitext(glb)[0]
    clear_scene()
    bpy.ops.import_scene.gltf(filepath=os.path.join(source, glb))
    remove_bone_shapes()
    cover_animation()
    use_lossless_colour(textures)
    expected = measure()
    if not expected["triangles"]:
        raise RuntimeError(f"{glb} contains no triangles")
    write_packed_images(os.path.join(work, f"{name}-images"))

    fbx = os.path.join(work, f"{name}-fbx", f"{name}.fbx")
    os.makedirs(os.path.dirname(fbx))
    bpy.ops.export_scene.fbx(filepath=fbx, path_mode="COPY", embed_textures=False,
                             bake_anim=bool(bpy.data.actions), add_leaf_bones=False)
    zip_folder(os.path.dirname(fbx), os.path.join(out, f"{name}-fbx.zip"))

    obj = os.path.join(work, f"{name}-obj", f"{name}.obj")
    os.makedirs(os.path.dirname(obj))
    bpy.ops.wm.obj_export(filepath=obj, path_mode="COPY", export_materials=True)
    zip_folder(os.path.dirname(obj), os.path.join(out, f"{name}-obj.zip"))

    stl = os.path.join(out, f"{name}.stl")
    bpy.ops.wm.stl_export(filepath=stl)
    usdz = os.path.join(out, f"{name}.usdz")
    bpy.ops.wm.usd_export(filepath=usdz, export_animation=bool(bpy.data.actions))
    blend = os.path.join(out, f"{name}.blend")
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True, copy=True)

    checks = []
    for label, skeleton, load in (
        ("fbx", True, lambda: bpy.ops.import_scene.fbx(filepath=fbx)),
        ("obj", False, lambda: bpy.ops.wm.obj_import(filepath=obj)),
        ("stl", False, lambda: bpy.ops.wm.stl_import(filepath=stl)),
        ("usdz", True, lambda: bpy.ops.wm.usd_import(filepath=usdz)),
        ("blend", True, lambda: bpy.ops.wm.open_mainfile(filepath=blend)),
    ):
        clear_scene()
        load()
        found = measure()
        checks.append((f"{name}.{label}", expected, found, same(expected, found, skeleton)))
    return checks


def main():
    source, out, textures = parse_args()
    glbs = sorted(f for f in os.listdir(source) if f.lower().endswith(".glb"))
    if not glbs:
        print("no .glb file in", source)
        sys.exit(1)
    os.makedirs(out, exist_ok=True)
    work = os.path.join(out, "_work")
    shutil.rmtree(work, ignore_errors=True)

    checks = [check for glb in glbs for check in restore(glb, source, textures, out, work)]
    clear_scene()
    shutil.rmtree(work, ignore_errors=True)

    print("\nCHECK")
    for label, expected, found, ok in checks:
        print(f"  {'OK   ' if ok else 'WRONG'} {label}: {found} expected {expected}")
    passed = all(ok for *_, ok in checks)
    print("ALL OK" if passed else "SOMETHING IS WRONG: do not use these files")
    sys.exit(0 if passed else 1)


main()
