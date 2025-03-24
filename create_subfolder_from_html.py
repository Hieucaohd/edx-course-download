import os
import argparse
import json
import requests
from bs4 import BeautifulSoup
from docx import Document

from utils import clean_folder_name

def create_subfolder_from_html(base_path=".", html_content="", create_folder_videos=False, create_docs_in_videos=False, create_folder_questions=False):
    soup = BeautifulSoup(html_content, "lxml")
    div_element = soup.find("div", class_="sequence-navigation-tabs d-flex flex-grow-1")
    if div_element:
        # Lấy tất cả phần tử con bên trong thẻ div
        children = div_element.find_all(recursive=False)  # recursive=False chỉ lấy phần tử con trực tiếp
    else:
        children = soup.find_all("a")

    for i, child in enumerate(children):
        subfolder_path = os.path.join(base_path, clean_folder_name(f"{i+1}-{child.get('title')}"))
        os.makedirs(subfolder_path, exist_ok=True)
        print(f"Created subfolder: {subfolder_path}")
        i = 1
        if create_folder_videos:
            videos_folder_name = f"{i}-videos"
            os.makedirs(os.path.join(subfolder_path, videos_folder_name), exist_ok=True)
            docs_in_video_path = os.path.join(subfolder_path, videos_folder_name, "docs.docx")
            if create_docs_in_videos and not os.path.exists(docs_in_video_path):
                Document().save(docs_in_video_path)
            i += 1
        if create_folder_questions:
            question_folder_name = f"{i}-questions"
            os.makedirs(os.path.join(subfolder_path, question_folder_name), exist_ok=True)
            question_file_path = os.path.join(subfolder_path, question_folder_name, "questions.docx")
            if not os.path.exists(question_file_path):
                Document().save(question_file_path)



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chương trình ví dụ về truyền tham số.")
    parser.add_argument("--sub_folder_path", type=str, help="Đường dẫn tới folder cần tạo các folder con, trong folder này phải chứa file list_sub_folder.html")
    parser.add_argument("--create_videos_folder", action="store_true", help="Tạo folder videos", default=False)
    parser.add_argument("--create_docs_in_videos", action="store_true", help="Tạo file docs trong folder videos", default=False)
    parser.add_argument("--create_questions_folder", action="store_true", help="Tạo folder questions", default=False)
    args = parser.parse_args()
    
    with open(os.path.join(args.sub_folder_path, "list_sub_folder.html"), "r", encoding="utf-8") as file:
        page_content = file.read()
    create_subfolder_from_html(args.sub_folder_path, page_content, args.create_videos_folder, args.create_docs_in_videos, args.create_questions_folder)