import multiprocessing
import sys

ORIG_SYS_PATH = list(sys.path) # Make a new instance of sys.path

import bpy # Here, the sys.path is severely messed with, screws up the import 
           # in the new process that is created in multiprocessing.Pool()
BPY_SYS_PATH = list(sys.path) # Make instance of `bpy`'s modified sys.path

import re
import time
from typing import Optional
import shutil
#from wrapt_timeout_decorator import *
#from conf_my_program import conf_my_program

approximating = True

def apply_transforms(obj):
    matrix = obj.matrix_world.copy()
    for vert in obj.data.vertices:
        vert.co = matrix @ vert.co
    obj.matrix_world.identity()

def apply_modifs(obj):
    bpy.context.view_layer.objects.active = obj
    for modifier in obj.modifiers:
        if modifier.type in ['MIRROR', 'ARRAY']:
            bpy.ops.object.modifier_apply(
                modifier=modifier.name
            )
    pass

def to_txt(hash: Optional[str], rot: Optional[str], path: Optional[str], save_full_poly = False):

    #bpy.ops.object.mode_set(mode='OBJECT', toggle=False)

    try:
        bpy.ops.object.mode_set(mode='OBJECT', toggle=False)
    except:
        pass

    objects = bpy.data.objects

    print(f"There are {len(objects)} objects in scene at")

    for obj in objects:
        if obj.type == 'MESH':
            try:
                obj.select_set(True)
                # apply mirror modifier if it exists 
                apply_modifs(obj)
                # apply transforms of object
                apply_transforms(obj)
            except:
                pass
            
    bpy.ops.object.join()

    name = re.sub(".blend", "", bpy.data.filepath.split('\\')[-1]) 
    name = re.sub("\.|\s", "_", name)
    if rot != "":
        name = rot
    if hash:
        name = name + "__" + hash + ".txt"
    else:
        name = name + ".txt"
    #save_to_file = f'/mnt/d/diploma/objaverse/objaverse_txt/{name}'
    save_to_file = name # include name of subfolder for additional context
    
    vertices = [(vert.co.x, vert.co.y, vert.co.z) for vert in bpy.context.object.data.vertices]
    if approximating:
        approx_by = 3
        vertices = [(round(vert[0], approx_by), round(vert[1], approx_by), round(vert[2], approx_by)) for vert in vertices]
    faces = [[vert for vert in polygon.vertices] for polygon in bpy.context.object.data.polygons]

    # rewrite to put the text in a .csv file

    if save_full_poly:
        polygons = []

        for polygon in faces:
            vert_coords = []
            for vert_id in polygon:
                vert_coords.append(vertices[vert_id])
            polygons.append(vert_coords)

        polygons = sorted(polygons)

        with open(save_to_file, 'w') as file:
            file.write('polygons = ' + str(polygons))
            file.close()
            # cnage to shutil.copy2 when downlaoding models
            if path != "":
                shutil.move(save_to_file, path)
            else:
                shutil.move(save_to_file, './objaverse_txt')

        print(f"{name} converted to text")

    else:
        with open(save_to_file, 'w') as file:
            file.write('verts = ' + str(vertices) + '\n' + 'faces = ' + str(faces) + '\n')
            file.close()
            # cnage to shutil.copy2 when downlaoding models
            if path != "":
                shutil.move(save_to_file, path)
            else:
                shutil.move(save_to_file, './objaverse_txt')

        print(f"{name} converted to text")