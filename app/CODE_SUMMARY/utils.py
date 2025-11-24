import os
from tqdm import tqdm
from multiprocessing import Pool
import shutil
def process_file(file_path):
    failed_files = []
    try:
        with open(file_path, 'r', encoding='utf-8') as input_file:
            content = input_file.read()
        return file_path, content, None
    except UnicodeDecodeError:
        failed_files.append(file_path)
        return file_path, None, "Failed to decode the file, as it is not saved with UTF-8 encoding."


def write_directory_structure_to_file(directory_path, exclude_files):
    result_str = ""
    #print(f"Reading files from {directory_path}")
    for root, _, files in os.walk(directory_path):
        for file in files:
            file_path = os.path.join(root, file)
            if any(exclude in file_path for exclude in exclude_files):
                # print(f"Skipping file {file_path}")
                continue
            result_str += f"--- START: {file_path} ---\n"
            try:
                with open(file_path, 'r', errors='ignore') as f:
                    file_content = f.read()
                    result_str += file_content + "\n"
            except Exception as e:
                result_str += f"Error reading file: {e}\n"
            result_str += f"--- END FILE: {file_path} ---\n"
            os.remove(file_path)
    # print("file path", file_path)  
    #print("directory path", directory_path)      
    return result_str,directory_path


def read_and_convert_files_to_string(file_paths):
    try:
        with open(file_paths, 'r') as file:
            content = file.read()
    except Exception as e:
        print(f"Could not read file {file_paths}: {e}")
    return content


def create_directory_structure(root_dir):
    structure = []

    try:
        for dirpath, dirnames, filenames in os.walk(root_dir):
            level = dirpath.replace(root_dir, '').count(os.sep)
            indent = ' ' * 4 * level
            structure.append(f"{indent}{os.path.basename(dirpath)}/")
            subindent = ' ' * 4 * (level + 1)
            for f in filenames:
                structure.append(f"{subindent}{f}")
    except Exception as e:
        print(f"Error while walking through the directory: {e}")

    return "\n".join(structure)


def write_structure_to_file(structure, output_file):
    try:
        with open(output_file, 'w') as file:
            file.write(structure)
    except Exception as e:
        print(f"Could not write to file {output_file}: {e}")
