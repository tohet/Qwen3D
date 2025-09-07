import os
import shutil
from itertools import chain
from statistics import median
from transformers import AutoTokenizer
import torch
from tqdm import tqdm

full_polugons = True
vertex_sorting = True
most_common_coord_filtering = False
filter_most_common_coord_vals = True

token_length_check = True
max_token_length = 7000#32768 

if token_length_check:
    device = torch.device("cuda")
    #tokenizer = AutoTokenizer.from_pretrained("D:/diploma/trainer_output_/checkpoint-1377", trust_remote_code=True)
    model_dir = "Qwen/Qwen3-14B"
    tokenizer = AutoTokenizer.from_pretrained(model_dir, use_fast=True)

def most_common_coords_sort_out(used, coord_median = None) -> bool:
    if not used:
        return True
    else:
        return coord_median != 0.0 and coord_median != 1.0 and coord_median != 0.5

def check_value_of_coords(used, coords_list, margin) -> bool:
    if not used:
        return True
    else:
        for val in [0.0, 1.0, 0.5]:
            precent = coords_list.count(val)/len(coords_list)
            if precent >= margin:
                return False
        return True

def check_mesh_chars(folder_path, txt_mesh_path, train_path, approximating):
    full_mesh_path = folder_path + txt_mesh_path
    # check file size - must be under 200 kb (204800 bytes) (roughly 100k tokens and 2000 polygons)
    # must also be higher than 10 to exclude all particle tests
    # 104800 bytes for 1000 faces
    if os.path.getsize(full_mesh_path) > 5240 and os.path.getsize(full_mesh_path) < 9240: # orig - no lower than 10240 and no higher than 104800 
        # create verts and faces litst
        #print(full_mesh_path)
        with open(full_mesh_path) as f:
            exec(f.read(),globals())
        # calculate the amount of quads and check if it exeeds all other face types
        vert_valences = [len(x) for x in faces]
        try:
            vert_mode = max(set(vert_valences), key=vert_valences.count)

            # check if mode (?) is 4
            # sort out meshes with many 0.000 coordinates
            coord_median = median(list(chain(*verts)))

            if vert_mode == 4 and most_common_coords_sort_out(most_common_coord_filtering, coord_median=coord_median) and check_value_of_coords(filter_most_common_coord_vals, list(chain(*verts)), 0.03):
                # save the txt in another folder for training
                
                if approximating:
                    approx_by = 3
                    vertices = [(round(vert[0], approx_by), round(vert[1], approx_by), round(vert[2], approx_by)) for vert in verts]

                    if vertex_sorting:
                        polygons = []

                        for polygon in faces:
                            vert_coords = []
                            for vert_id in polygon:
                                vert_coords.append(vertices[vert_id])
                            polygons.append(vert_coords)

                        polygons = sorted(polygons)

                        new_mesh_path = train_path + txt_mesh_path

                        if not full_polugons:
                            vertices = []
                            faces_new = []
                            for polygon in polygons:
                                face_ids = []
                                for coord in polygon:
                                    vertices.append(coord)
                                    face_ids.append(vertices.index(coord))
                                faces_new.append(face_ids)
                            
                            with open(new_mesh_path, 'w') as file:
                                file.write('verts = ' + str(vertices) + '\n' + 'faces = ' + str(faces_new) + '\n')
                                file.close()
                        else:
                            if token_length_check:
                                tokenized_sequence = tokenizer(str(polygons))
                                if (len((tokenized_sequence[0].tokens)) <= max_token_length):
                                    with open(new_mesh_path, 'w') as file:
                                        file.write('polygons = ' + str(polygons))
                                        file.close()
                                else:
                                    print("Sequence is too long")
                            else:
                                with open(new_mesh_path, 'w') as file:
                                        file.write('polygons = ' + str(polygons))
                                        file.close()
                    else:
                        new_mesh_path = train_path + txt_mesh_path

                        with open(new_mesh_path, 'w') as file:
                            file.write('verts = ' + str(vertices) + '\n' + 'faces = ' + str(faces) + '\n')
                            file.close()
                else:
                    shutil.copy(full_mesh_path, train_path)

                
        except Exception as e:
            print(e)
            print("Failed to count mesh faces")
        pass
    pass

# quantization ?
# 0.22169925272464752 - vert in data (18 nums after dot 8 tokens)
# 0.854431 m(?)


if __name__ == '__main__':
    # input your own paths !
    orig_folder_path = "D:/Qwen3D/Data_Collector/objaverse_txt"  
    txt_train_path = "D:/Qwen3D/filtered" 
    for file in tqdm(os.listdir(orig_folder_path)):
        filename = os.fsdecode(file)
        try:
            check_mesh_chars(orig_folder_path, filename, txt_train_path, True)
        except Exception as e:
            print(e)
            print("Broke, moving on")