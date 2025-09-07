# import multiprocessing
# import sys

# ORIG_SYS_PATH = list(sys.path) # Make a new instance of sys.path

import bpy # Here, the sys.path is severely messed with, screws up the import 
#            # in the new process that is created in multiprocessing.Pool()
# BPY_SYS_PATH = list(sys.path) # Make instance of `bpy`'s modified sys.path
#from bpy import ops
import os
from typing import Any, Dict, Hashable
from urllib.parse import urlparse
import objaverse.xl as oxl
from objaverse import load_lvis_annotations
import pandas as pd
from mesh2txt import to_txt
import re
import shutil
import os
import subprocess

#shutil.rmtree(os.path.expanduser("~/.objaverse"), ignore_errors=True)

def append_row(df, row):
    return pd.concat([
                df, 
                pd.DataFrame([row], columns=row.index)]
           ).reset_index(drop=True)

def get_downloaded_df(dir_name) -> list:
    downloaded = []
    for file in os.listdir(dir_name):
        filename = os.fsdecode(file)
        re_name = re.split("__", filename)[1]
        re_name = re.sub(".txt", "", re_name)
        downloaded.append(re_name)
    return downloaded

def count_files_in_dir(dir: str):
    _, _, files = next(os.walk(dir))
    return len(files)

def handle_found_object(
    local_path: str,
    file_identifier: str,
    sha256: str,
    metadata: Dict[Hashable, Any]
) -> None:
    # open downloaded.csv to check if file is there
    #downloaded = pd.read_csv("downloaded.csv", sep='\t', on_bad_lines='skip')

    # read csv, turn it to df
    if bool(re.search(".blend", file_identifier)):
        #df_to_delete_from = pd.read_csv(csv_path, sep='\t', on_bad_lines='skip')
        try:
            bpy.ops.wm.open_mainfile(filepath=local_path)
            to_txt(sha256, "", "")
            print(f"Parsed {sha256}")
            bpy.ops.wm.quit_blender()
        except Exception as e:
            print(e)
            print(f"Failed to parse {sha256}")
            bpy.ops.wm.quit_blender()

        # remove object from df
        #df_to_delete_from.drop(index=df_to_delete_from.loc[df_to_delete_from['sha256'] == sha256].index, inplace=True)
        #save it as csv
    #print(f"{len(df_to_delete_from.index)} blend entries remaining")
        #df_to_delete_from.to_csv("annot_blens.csv", sep='\t', index=False)

        # add_to_downloaded = pd.Series({'fileIdentifier':file_identifier, 'source':'whatever', 'license': 'whatever', 'license': 'whatever', 'fileType': 'whatever', 'sha256': sha256, 'metadata': 'whatever'})
        # downloaded = append_row(downloaded, add_to_downloaded)
        # downloaded.to_csv("downloaded.csv", sep='\t', index=False)
    else:
        print("Not .blend file, skipping")
        # df_to_delete_from = pd.read_csv(csv_path, sep='\t', on_bad_lines='skip')
        # df_to_delete_from.drop(index=df_to_delete_from.loc[df_to_delete_from['sha256'] == sha256].index, inplace=True)
        # df_to_delete_from.to_csv("annot_blens.csv", sep='\t', index=False)
        # add_to_downloaded = pd.Series({'fileIdentifier':file_identifier, 'source':'whatever', 'license': 'whatever', 'license': 'whatever', 'fileType': 'whatever', 'sha256': sha256, 'metadata': 'whatever'})
        # downloaded = append_row(downloaded, add_to_downloaded)
        # downloaded.to_csv("downloaded.csv", sep='\t', index=False)

        # remove files from /tmp to not run out of space
        # sudo rm -rf /tmp/*

def get_sources():
    annotations = oxl.get_annotations(
    download_dir="~/.objaverse"
    )
    #get some objects of each source and add them at the end so the init of oxl doesn't s freak out 
    #all_sources = {"github", "thingiverse", "smithsonian", "sketchfab"}
    annt_thing = annotations.loc[annotations['source'] == "thingiverse"].sample(1)
    annt_smith = annotations.loc[annotations['source'] == "smithsonian"].sample(1)
    annt_sketch = annotations.loc[annotations['source'] == "sketchfab"].sample(1)
    
    check_pass_df = pd.concat([annt_thing, annt_smith, annt_sketch])
    return check_pass_df

if __name__ == '__main__':
    # get mesh annotations
    # annotations = oxl.get_annotations(
    #     download_dir="./objaverse"
    # )
    # get only blend annotations 
    # annot_blens = annotations.loc[annotations['fileType'] == "blend"]
    # annot_blens = annot_blens.sample(20)
    #print(annot_blens.shape[0])
    print(os.listdir())
    annot_blens = pd.read_csv("annot_blens.csv", sep='\t', on_bad_lines='skip')
    # Replace with getting downloaded dataframe from names of files in objaverse_txt folder
    downloaded = get_downloaded_df("./objaverse_txt")
    annot_blens = annot_blens[~annot_blens['sha256'].isin(downloaded)]
    #check_pass_df = get_sources()
    #annot_blens = pd.concat([annot_blens, check_pass_df])
    #annot_blens = annot_blens[annot_blens['source'].isin(["github", "thingiverse", "smithsonian", "sketchfab"])]
    # download blends 
    while True:
        try:
            oxl.download_objects(
                objects=annot_blens,
                download_dir=None,
                handle_found_object=handle_found_object,
                processes=None
            )
        except Exception as e:
            print("Load cycle broke")
            print(e)
            bpy.ops.wm.quit_blender()
            try:
                subprocess.run("rm -rf /tmp/tmp*",shell=True, check=True)
                print("Removed tmp")
            except:
                print("Failed to remove tmp")
            #annot_blens = pd.read_csv("annot_blens.csv", sep='\t', on_bad_lines='skip')
            #check_pass_df = get_sources()
            #annot_blens = pd.concat([annot_blens, check_pass_df])
            #annot_blens = annot_blens[annot_blens['source'].isin(["github", "thingiverse", "smithsonian", "sketchfab"])]
            annot_blens = pd.read_csv("annot_blens.csv", sep='\t', on_bad_lines='skip')

            # Replace with getting downloaded dataframe from names of files in objaverse_txt folder
            downloaded = get_downloaded_df("./objaverse_txt")
            annot_blens = annot_blens[~annot_blens['sha256'].isin(downloaded)]