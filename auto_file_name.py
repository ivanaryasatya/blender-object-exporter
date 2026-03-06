import bpy
import os
import re
export_folder = r"G:\My Drive\Beta Pictoris - shooter robot\3D file\3D_print_part"
txt_version_path = r"G:\My Drive\Beta Pictoris - shooter robot\3D file\Name_list\file_list.txt"
txt_part_path = r"G:\My Drive\Beta Pictoris - shooter robot\3D file\Name_list\part_list.txt"

if not os.path.exists(export_folder):
    os.makedirs(export_folder)

for txt_path in [txt_version_path, txt_part_path]:
    folder_txt = os.path.dirname(txt_path)
    if not os.path.exists(folder_txt):
        os.makedirs(folder_txt)

    if not os.path.exists(txt_path):
        with open(txt_path, "w", encoding="utf-8"):
            pass


selection = bpy.context.selected_objects

if not selection:
    print("⚠ Tidak ada objek yang dipilih!")
else:
    bpy.ops.object.select_all(action='DESELECT')
    
    with open(txt_version_path, "r", encoding="utf-8") as f:
        existing_txt_files = [line.strip() for line in f.readlines()]

    for obj in selection:
        obj.select_set(True)

        clean_name = bpy.path.clean_name(obj.name)

        pattern = re.compile(rf"^{re.escape(clean_name)}_XP(\d+)\.stl$")
        existing_versions = []

        for file in existing_txt_files:
            match = pattern.match(file)
            if match:
                existing_versions.append(int(match.group(1)))

        version = 1
        if existing_versions:
            version = max(existing_versions) + 1

            for old_version in existing_versions:
                old_file = f"{clean_name}_XP{old_version}.stl"
                old_path = os.path.join(export_folder, old_file)
                if os.path.exists(old_path):
                    os.remove(old_path)

        filename = f"{clean_name}_XP{version}.stl"
        filepath = os.path.join(export_folder, filename)

        try:
            bpy.ops.wm.stl_export(filepath=filepath, export_selected_objects=True)
        except AttributeError:
            bpy.ops.export_mesh.stl(filepath=filepath, use_selection=True)

        obj.select_set(False)

    all_stl_files = [
        f for f in os.listdir(export_folder)
        if f.lower().endswith(".stl")
    ]
    all_stl_files.sort(key=str.lower)

    with open(txt_version_path, "w", encoding="utf-8") as f:
        for name in all_stl_files:
            f.write(name + "\n")

    part_names = set()

    for name in all_stl_files:
        base = re.sub(r"_XP\d+\.stl$", "", name)
        part_names.add(base)

    part_list = sorted(part_names, key=str.lower)

    with open(txt_part_path, "w", encoding="utf-8") as f:
        for name in part_list:
            f.write(name + "\n")

    for obj in selection:
        obj.select_set(True)

    print("✅ SELESAI! Export STL + 2 file TXT berhasil dibuat.")