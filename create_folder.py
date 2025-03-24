import os
import argparse
import json
import requests
from bs4 import BeautifulSoup
from docx import Document

# C:\Users\ADMIN\python_all_version\python.exe create_folder.py


def create_folders_from_dict(folder_dict, base_path="."):
    """
    Tạo folder từ dict, key là tên folder cha và value là list các folder con.

    Args:
        folder_dict (dict): Dict chứa thông tin các folder.
        base_path (str): Đường dẫn gốc để tạo các folder (mặc định là thư mục hiện tại).
    """
    for i, (parent_folder, subfolders) in enumerate(folder_dict.items()):
        parent_folder = f"{i+1} - {parent_folder}"
        if ":" in parent_folder:
            parent_folder = parent_folder.replace(":", "-")
        # Tạo đường dẫn cho folder cha
        parent_path = os.path.join(base_path, parent_folder)
        # Tạo folder cha nếu chưa tồn tại
        os.makedirs(parent_path, exist_ok=True)
        print(f"Created parent folder: {parent_path}")

        # Tạo các folder con trong folder cha
        for j, subfolder in enumerate(subfolders):
            subfolder_path = os.path.join(parent_path, f"{j+1} - {subfolder}")
            os.makedirs(subfolder_path, exist_ok=True)
            print(f"  Created subfolder: {subfolder_path}")
            
            file_content_and_handout_path = os.path.join(subfolder_path, "Content and Handouts.docx")
            if subfolder.lower() == "overview" and not os.path.exists(file_content_and_handout_path):
                Document().save(file_content_and_handout_path)
                
            


# Ví dụ đầu vào


# Gọi hàm để tạo folder


def create_folders_for_retation(base_path=".", total_questions=1):
    """
    Tạo folder từ dict, key là tên folder cha và value là list các folder con.

    Args:
        folder_dict (dict): Dict chứa thông tin các folder.
        base_path (str): Đường dẫn gốc để tạo các folder (mặc định là thư mục hiện tại).
    """
    for i in range(total_questions):
        subfolder_path = os.path.join(base_path, f"Question {i + 1}")
        os.makedirs(subfolder_path, exist_ok=True)
        print(f"  Created subfolder: {subfolder_path}")


def create_folders_for_question(base_path=".", total_questions=1):
    """
    Tạo folder từ dict, key là tên folder cha và value là list các folder con.

    Args:
        folder_dict (dict): Dict chứa thông tin các folder.
        base_path (str): Đường dẫn gốc để tạo các folder (mặc định là thư mục hiện tại).
    """
    for i in range(total_questions):
        subfolder_path = os.path.join(base_path, f"Question {i + 1}")
        os.makedirs(subfolder_path, exist_ok=True)
        print(f"  Created subfolder: {subfolder_path}")


def create_folders_for_lecture(base_path=".", total_questions=1):
    """
    Tạo folder từ dict, key là tên folder cha và value là list các folder con.

    Args:
        folder_dict (dict): Dict chứa thông tin các folder.
        base_path (str): Đường dẫn gốc để tạo các folder (mặc định là thư mục hiện tại).
    """
    for i in range(total_questions):
        subfolder_path = os.path.join(base_path, f"{i + 1}")
        os.makedirs(subfolder_path, exist_ok=True)
        print(f"  Created subfolder: {subfolder_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chương trình ví dụ về truyền tham số.")
    parser.add_argument("--course", type=str, help="đường dẫn tới khóa học")
    parser.add_argument("--folder_type", type=str, choices=["all", "retation", "question", "lecture"], help="Kiểu tạo")
    args = parser.parse_args()
    
    if args.folder_type == "all":
        with open(os.path.join(args.course, "course_structure.json"), "r", encoding="utf-8") as file:
            folder_structure = json.load(file)
        create_folders_from_dict(folder_structure, base_path=args.course)

        
    # create_folders_for_retation(f"./4 - Module 12- Options, Part I/3 - Recitation", 5)
    # create_folders_for_retation(f"./4 - Module 12- Options, Part I/4 - Problem Set", 6)
    # create_folders_for_lecture(f"./4 - Module 12- Options, Part I/2 - Lecture", 9)


# https://learning.edx.org/course/course-v1:MITx+15.415.2x+2T2024/home
