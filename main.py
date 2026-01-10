from auto_by_selenium import *
import os
from pathlib import Path
import shutil

def get_all_sub_folders(root_path="."):
    list_sub_folders = []
    
    # Only get direct subfolders of root_path
    if os.path.isdir(root_path):
        for dir_name in os.listdir(root_path):
            full_path = os.path.join(root_path, dir_name)
            if os.path.isdir(full_path):
                try:
                    module_number = int(dir_name.split("-")[0])
                    if "Module" in dir_name:
                        list_sub_folders.append((module_number, True, dir_name, full_path))
                    else:
                        list_sub_folders.append((module_number, False, dir_name, full_path))
                except (ValueError, IndexError):
                    # Skip folders that don't start with a number
                    pass
    
    list_sub_folders.sort(key=lambda x: x[0])
    return list_sub_folders

def print_all_sub_folders(list_sub_folders):
    print("Found Module Folders:")
    print("=" * 80)
    for i, folder in enumerate(list_sub_folders, 1):
        module_number, is_module, dir_name, full_path = folder
        module_type = "Module" if is_module else "Non-Module"
        print(f"{i}. [{module_type}] {dir_name} -> {full_path}")
    print(f"\nTotal: {len(list_sub_folders)} module folders found\n")

def remove_all_subfolders(folder_path):
    """Remove all subfolders in a given folder"""
    if os.path.isdir(folder_path):
        for dir_name in os.listdir(folder_path):
            full_path = os.path.join(folder_path, dir_name)
            if os.path.isdir(full_path):
                try:
                    shutil.rmtree(full_path)
                    print(f"Removed: {full_path}")
                except Exception as e:
                    print(f"Failed to remove {full_path}: {e}")
    else:
        print(f"Path does not exist: {folder_path}")


def ask_continue():
    is_continue = input("Do you want to continue? (y/n): ")
    if is_continue.lower() != 'y':
        print("Operation cancelled by user.")
        return False
    return True


def run_crawl_all_module_folders(course_root_folder):
    driver = generate_driver("chrome")
    list_sub_folders = get_all_sub_folders(course_root_folder)
    print_all_sub_folders(list_sub_folders)
    is_continue = ask_continue()
    if not is_continue:
        return
    for i, folder in enumerate(list_sub_folders, 1):
        module_number, is_module, dir_name, full_path = folder
        module_type = "Module" if is_module else "Non-Module"
        print(f"\n\nProcessing {i}. [{module_type}] {dir_name} -> {full_path}\n")
        is_continue = ask_continue()
        if not is_continue:
            continue
        
        if is_module:
            # remove all subfolder in this folder
            remove_all_subfolders(full_path)
            save_for_overview(driver, os.path.join(full_path, "1 - Overview"))
            save_for_lecture(driver, os.path.join(full_path, "2 - Lecture"))
            save_for_recitation(driver, os.path.join(full_path, "3 - Recitation"))
            save_for_question(driver, os.path.join(full_path, "4 - Problem Set"))
            pass
        else:
            welcome_sub_folders = get_all_sub_folders(full_path)
            for j, welcome_folder in enumerate(welcome_sub_folders, 1):
                _, _, welcome_dir_name, welcome_full_path = welcome_folder
                print(f"\n\n  Processing Welcome Subfolder {j}. {welcome_dir_name} -> {welcome_full_path}\n")
                remove_all_subfolders(welcome_full_path)
                save_for_welcome(driver, welcome_full_path)
        
        


"""
How to use:
    Make sure you are opening the session of course in chrome
    Also make sure the following folder empty, then run each function:
for the welcome page:
    save_for_welcome(driver, r"2- Foundations of Modern Finance II\1 - Welcome to the MITx MicroMasters Program in Finance and FMF II\1 - Program Overview")
This for each module:
    save_for_overview(driver, r"Derivatives Markets Advanced Modeling and Strategies\12 - Module 10- Securitization\1 - Overview")
    save_for_lecture(driver, r"Derivatives Markets Advanced Modeling and Strategies\12 - Module 10- Securitization\2 - Lecture")
    save_for_recitation(driver, r"Derivatives Markets Advanced Modeling and Strategies\12 - Module 10- Securitization\3 - Recitation")
    save_for_question(driver, r"Derivatives Markets Advanced Modeling and Strategies\6 - Module 4- Options Strategies and Pricing Basics\4 - Problem Set 4 (8 Questions)")
"""

"""this will go through all module in the course and download the content"""
# course_root_folder = "4- Mathematical Methods for Quantitative Finance"
# run_crawl_all_module_folders(course_root_folder)


"""This will go each welcome and module one by one"""
driver = generate_driver("chrome")

# welcome_folder = r"3- Financial Accounting\1 - Welcome to the MITx MicroMasters Program in Finance and Financial Accounting"
# save_for_welcome(driver, os.path.join(welcome_folder, "1 - Program Overview"))
# save_for_welcome(driver, os.path.join(welcome_folder, "2 - Course Overview"))
# save_for_welcome(driver, os.path.join(welcome_folder, "3 - Academic Integrity and edX Honor Code Pledge"))
# save_for_welcome(driver, os.path.join(welcome_folder, "4 - Financial Assistance"))
# save_for_welcome(driver, os.path.join(welcome_folder, "5 - Pre-Course Checklist"))


# module_folder = r"3- Financial Accounting\11 - Module 9 Banks"
# save_for_overview(driver, os.path.join(module_folder, "1 - Overview"))
# save_for_lecture(driver, os.path.join(module_folder, "2 - Lecture"))
# save_for_recitation(driver, os.path.join(module_folder, "3 - Recitation"))
# save_for_question(driver, os.path.join(module_folder, "4 - Problem Set"))


# module_folder = r"3- Financial Accounting\8 - Module 6 Introductory FSA (Part A) And Income Taxes (Part B)"
# save_for_overview(driver, os.path.join(module_folder, "1 - Overview"))
# save_for_lecture(driver, os.path.join(module_folder, "2 - Lecture Part A"))
# save_for_recitation(driver, os.path.join(module_folder, "3 - Recitation Part A"))
# save_for_lecture(driver, os.path.join(module_folder, "4 - Lecture Part B"))
# save_for_recitation(driver, os.path.join(module_folder, "5 - Recitation Part B"))


# prepare_exam_folder = r"3- Financial Accounting\12 - Preparing for the Exam"
# save_for_overview(driver, os.path.join(prepare_exam_folder, "Preparing for the Exam"))
