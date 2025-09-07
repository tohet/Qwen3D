# **Qwen3D - Create quad 3D grids with text**

This project is spirtual successor of [LlamaMesh](https://github.com/nv-tlabs/LLaMA-Mesh), a model that creates 3D images from textual prompts and outputs them as strings of textual coordinates for vertices and faces that can be used to rebuild the meshes. 

Qwen3D expands upon this idea by allowing the LLM to create more complex mesh coordinates - float values and not just integers limited to a specific range. This greatly expands the model's flexibility and allows for more complex shape generation. 

Additionally, Qwen3D is provided with a quad mesh filtering system that helps to train the model using only high-quality quad dominant 3D objects. 

### **How it works**

1. **Data collection** - Use Data_Collector -> download_models.py to aquire 3D meshes from [ObjaverseXL dataset](https://github.com/allenai/objaverse-xl). They will be saved in ojaverse-txt folder as .txt files.
2. **Data filtering** - Use Data_Collector -> filter_txt_meshes.py to filter out meshes that are not quad-dominant. You can adjust the filtering settings for your task at hand. You can also use rotate_and_save_meshes.py to augment the data via rotating the existing meshes and taking their textual coordinates. 
3. **Dataset preparation** - Use format_dataset_for_train.ipynb to pack the data in format that is appropriate for the supervised model training. You can adjust the prompt used in training here.
4. **Training and Inference** - train_and_inference.ipynb can be used to train the model and/or generate 3D mesh coordinates as text outputs.
5. **Turning text coordinates to 3D images** - Save text coordinates as .txt file, launch txt2mesh.py in the API of Blender 3D and insert the .txt file's path. The 3D mesh will be created. 


### **Avaliable models**


*   https://huggingface.co/tonyALTR/3D_native_full_poly_6ep
*   https://huggingface.co/tonyALTR/3D_native_full_poly_rot_6ep
* https://huggingface.co/tonyALTR/3D_native_6ep

* https://huggingface.co/tonyALTR/3D_native_rot_6ep


### **Avaliable datasets**

* https://huggingface.co/datasets/tonyALTR/3D_full_poly_rot_gen
* https://huggingface.co/datasets/tonyALTR/3D_native_rot_gen
* https://huggingface.co/datasets/tonyALTR/3D_native_gen
* https://huggingface.co/datasets/tonyALTR/3D_full_poly_gen

### **Citation**
https://www.hse.ru/en/edu/vkr/1054020600 