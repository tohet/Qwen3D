folder = "D:/diploma/txt_100_kb/"
file_name = "29187.txt"

full_polys = True

#execfile(folder+file_name)
# with open(folder+file_name) as f:
with open("C:/Users/Тоня/Desktop/q_hat.txt") as f:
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

import bpy
mesh_data = bpy.data.meshes.new("new_mesh")
mesh_data.from_pydata(verts, [], faces)
mesh_data.update()
mesh = bpy.data.objects.new("new_mesh", mesh_data)
bpy.context.scene.collection.objects.link(mesh)