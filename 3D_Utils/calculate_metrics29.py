import bpy
import numpy as np

def get_vertex_coordinates(mesh_object):
    arr1 = np.array([v.co for v in mesh_object.data.vertices], dtype=np.float32)
    structured_arr = np.zeros(arr1.shape[0], dtype=[('X', np.float32), ('Y', np.float32), ('Z', np.float32)])
    structured_arr['X'] = arr1[:, 0]
    structured_arr['Y'] = arr1[:, 1]
    structured_arr['Z'] = arr1[:, 2]
    return structured_arr

# borrowed from https://pdal.io/en/stable/apps/chamfer.html  
def chamfer_distance(arr1, arr2):
    distance_1_to_2 = 0
    distance_2_to_1 = 0
    
    points1 = np.column_stack((arr1['X'], arr1['Y'], arr1['Z']))
    points2 = np.column_stack((arr2['X'], arr2['Y'], arr2['Z']))
    
    # Compute distance from each point in arr1 to arr2
    for p1 in points1:
        distances = np.sqrt(np.sum((points2 - p1)**2, axis=1))
        min_distance = np.min(distances)
        distance_1_to_2 += min_distance
    
    # Compute distance from each point in arr2 to arr1
    for p2 in points2:
        distances = np.sqrt(np.sum((points1 - p2)**2, axis=1))
        min_distance = np.min(distances)
        distance_2_to_1 += min_distance
    
    return (distance_1_to_2 + distance_2_to_1) / (len(arr1) + len(arr2))

# Optimized implementation of compute_mmd using chamfer_distance
def compute_mmd(S_g, S_r):
    # Using the provided chamfer_distance function directly
    mmd = chamfer_distance(S_g, S_r)
    return mmd

# Optimized implementation of compute_cov using chamfer_distance
def compute_cov(S_g, S_r):
    points1 = np.column_stack((S_g['X'], S_g['Y'], S_g['Z']))
    points2 = np.column_stack((S_r['X'], S_r['Y'], S_r['Z']))
    
    closest_indices = []
    
    # For each generated point, find which ref point is closest
    for p1 in points1:
        distances = np.sqrt(np.sum((points2 - p1)**2, axis=1))
        closest_idx = np.argmin(distances)
        closest_indices.append(closest_idx)
    
    unique_indices = np.unique(closest_indices)
    cov = len(unique_indices) / len(S_r)
    return cov

# Optimized implementation of compute_1nna using chamfer_distance
def compute_1nna(S_g, S_r):
    points1 = np.column_stack((S_g['X'], S_g['Y'], S_g['Z']))
    points2 = np.column_stack((S_r['X'], S_r['Y'], S_r['Z']))
    
    # Forward mapping: gen -> ref
    forward_map = []
    for p1 in points1:
        distances = np.sqrt(np.sum((points2 - p1)**2, axis=1))
        forward_map.append(np.argmin(distances))
    
    # Backward mapping: ref -> gen
    backward_map = []
    for p2 in points2:
        distances = np.sqrt(np.sum((points1 - p2)**2, axis=1))
        backward_map.append(np.argmin(distances))
    
    # Count mutual matches
    mutual_count = 0
    for g_idx, r_idx in enumerate(forward_map):
        if backward_map[r_idx] == g_idx:
            mutual_count += 1
    
    # 1-NNA score
    nna = mutual_count / (len(S_g) + len(S_r))
    return nna

def main():
    generated_collection_name = "Generated"
    reference_collection_name = "Reference"

    try:
        Sg_objs = bpy.data.collections[generated_collection_name].objects
        Sr_objs = bpy.data.collections[reference_collection_name].objects
    except KeyError:
        print("Required collections not found in scene.")
        return

    S_g = [get_vertex_coordinates(obj) for obj in Sg_objs if obj.type == 'MESH'][0]
    S_r = [get_vertex_coordinates(obj) for obj in Sr_objs if obj.type == 'MESH'][0]

    cd = chamfer_distance(S_g, S_r)
    
    # Print results
    print(f"CD: {cd}")

            # Compute metrics using custom Chamfer Distance
    mmd = compute_mmd(S_g, S_r)
    cov = compute_cov(S_g, S_r)
    nna = compute_1nna(S_g, S_r)

    print(f"MMD (mean min distance from Ref): {mmd:.6f}")
    print(f"COV (coverage): {cov:.4f}")
    print(f"1-NNA (mutual match accuracy): {nna:.4f}")

# Run the script
if __name__ == "__main__":
    main()