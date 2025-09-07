import bpy
import math
import re
import os
from mesh2txt import to_txt

orig_folder = "D:/diploma/txt_native_full_poly/"
dest_folder = "D:/diploma/txt_native_full_poly_rot/"
#file_name = "!!!!!!!!!!!!__55fa635bae6bddebfd4a145821fd3bcdcda9a64037fef827aaaba9d01804643c.txt"

full_polys = True

empty_object = bpy.data.objects.new("Empty", None)
bpy.context.collection.objects.link(empty_object)

for file in os.listdir(orig_folder):
    filename = os.fsdecode(file)
    full_path = orig_folder + filename
    #execfile(folder+file_name)

    with open(full_path) as f:
        exec(f.read())

    if full_polys:
        verts = []
        faces = []
        for polygon in polygons:
            face_ids = []
            for coord in polygon:
                verts.append(coord)
                face_ids.append(verts.index(coord))
            faces.append(face_ids)

    mesh_data = bpy.data.meshes.new("new_mesh")
    mesh_data.from_pydata(verts, [], faces)
    mesh_data.update()
    mesh = bpy.data.objects.new("new_mesh", mesh_data)
    bpy.context.scene.collection.objects.link(mesh)
    filename_split = re.split("__", filename)
    title = filename_split[0]
    hash_code = re.sub(".txt", "", filename_split[1])
    #select mesh
    bpy.data.objects["new_mesh"].select_set(True)
    bpy.context.view_layer.update()
    to_txt(hash=hash_code, rot=title, path=dest_folder)
    for i in range(0,3):
        bpy.context.active_object.rotation_euler[i] = math.radians(90)
        #take coords
        to_txt(hash=hash_code, rot=f"{i}_(rot)_{title}", path=dest_folder)
        #rotate back
        bpy.context.active_object.rotation_euler[i] = math.radians(-90)
    #bpy.data.objects.remove(bpy.context.object, do_unlink=True)
    object_to_delete = bpy.data.objects['new_mesh']
    bpy.data.objects.remove(object_to_delete, do_unlink=True)
    #bpy.ops.wm.quit_blender()