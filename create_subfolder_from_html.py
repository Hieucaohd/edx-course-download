import os
import argparse
import json
import requests
from bs4 import BeautifulSoup
from docx import Document

from utils import clean_folder_name
from config import ConfigHtmlElementClass

VIDEO_FOLDER_PATH_KEY = "video_folder_path"
QUESTION_FOLDER_PATH_KEY = "question_folder_path"
SUB_FOLDER_PATH_KEY = "sub_folder_path"

def create_subfolder_from_html(base_path=".", html_content="", create_folder_videos=False, create_docs_in_videos=False, create_folder_questions=False):
    soup = BeautifulSoup(html_content, "lxml")
    
    # with open("abc.html", "w", encoding="utf-8") as file:
    #     file.write(html_content)
    children = soup.find_all('span', class_=ConfigHtmlElementClass.get_beautiful_soup_class(ConfigHtmlElementClass.SPAN_SUB_TITLE_CLASS))

    save_paths = {}
    
    # print(children)
    for i, child in enumerate(children):
        subfolder_name = clean_folder_name(f"{i+1}-{child.get_text(strip=True)}")
        subfolder_path = os.path.join(base_path, subfolder_name)
        os.makedirs(subfolder_path, exist_ok=True)
        print(f"Created subfolder: {subfolder_path}")
        save_paths[subfolder_name] = {}
        save_paths[subfolder_name][SUB_FOLDER_PATH_KEY] = subfolder_path

        i = 1
        if create_folder_videos:
            videos_folder_name = f"{i}-videos"
            videos_folder_path = os.path.join(subfolder_path, videos_folder_name)
            os.makedirs(videos_folder_path, exist_ok=True)
            
            save_paths[subfolder_name][VIDEO_FOLDER_PATH_KEY] = videos_folder_path
            docs_in_video_path = os.path.join(subfolder_path, videos_folder_name, "docs.docx")
            if create_docs_in_videos and not os.path.exists(docs_in_video_path):
                Document().save(docs_in_video_path)
            i += 1
        if create_folder_questions:
            question_folder_name = f"{i}-questions"
            questions_folder_path = os.path.join(subfolder_path, question_folder_name)
            os.makedirs(questions_folder_path, exist_ok=True)
            save_paths[subfolder_name][QUESTION_FOLDER_PATH_KEY] = questions_folder_path
            question_file_path = os.path.join(subfolder_path, question_folder_name, "questions.docx")
            if not os.path.exists(question_file_path):
                Document().save(question_file_path)
    return save_paths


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