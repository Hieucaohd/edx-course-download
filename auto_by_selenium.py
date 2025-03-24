from selenium import webdriver
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from create_subfolder_from_html import (
    create_subfolder_from_html,
    VIDEO_FOLDER_PATH_KEY,
    QUESTION_FOLDER_PATH_KEY,
)
import requests
import os
from selenium.webdriver.common.keys import Keys
from PIL import Image
from selenium.webdriver.common.action_chains import ActionChains


# Kết nối với Chrome đang mở (đã bật remote-debugging)
# options = webdriver.ChromeOptions()
# options.debugger_address = "localhost:9222"
# driver = webdriver.Chrome(options=options)


def create_sub_folder(
    driver: webdriver.Edge,
    source_folder,
    create_folder_videos=False,
    create_docs_in_videos=False,
    create_folder_questions=False,
):
    html = driver.page_source
    save_paths = create_subfolder_from_html(
        source_folder,
        html,
        create_folder_videos,
        create_docs_in_videos,
        create_folder_questions,
    )
    is_ok = input("Does it create sub folder? (Y/N): ").lower() == "y"
    if is_ok:
        return save_paths
    else:
        raise Exception("Failed to create sub folder")


def download_video(video_file_element, save_path):
    video_file_url = video_file_element.get_attribute("href")
    filename = os.path.join(save_path, f"video.mp4")
    if os.path.exists(filename):
        print("Video exists")
        return
    response = requests.get(video_file_url, stream=True)
    with open(filename, "wb") as file:
        for chunk in response.iter_content(chunk_size=1024):
            file.write(chunk)


def download_sub_rip_file(sub_rip_file_element, save_path):
    sub_rip_file_url = sub_rip_file_element.get_attribute("href")
    filename = os.path.join(save_path, f"subrip.srt")
    if os.path.exists(filename):
        print("sub rip file exists")
        return
    response = requests.get(sub_rip_file_url, stream=True)
    with open(filename, "wb") as file:
        for chunk in response.iter_content(chunk_size=1024):
            file.write(chunk)


def download_sup_file(sub_file_element, save_path):
    sup_file_url = sub_file_element.get_attribute("href")
    filename = os.path.join(save_path, f"sub.txt")
    if os.path.exists(filename):
        print("sub file text exists")
        return
    response = requests.get(sup_file_url, stream=True)
    with open(filename, "wb") as file:
        for chunk in response.iter_content(chunk_size=1024):
            file.write(chunk)


def download_files(
    video_file_element, sub_rip_file_element, sub_file_element, save_info
):

    download_video(video_file_element, save_info[VIDEO_FOLDER_PATH_KEY])
    download_sub_rip_file(sub_rip_file_element, save_info[VIDEO_FOLDER_PATH_KEY])
    download_sup_file(sub_file_element, save_info[VIDEO_FOLDER_PATH_KEY])


def save_screen_page(driver: webdriver.Edge, save_path, file_name="full_screenshot.png", overwrite=False):
    file_path = os.path.join(save_path, file_name)
    if os.path.exists(file_path):
        if not overwrite:
            print("File screenshot already exists")
            return
    total_height = driver.execute_script("return document.body.scrollHeight")
    viewport_height = driver.execute_script("return window.innerHeight")

    # Tạo danh sách ảnh
    images = []
    y_offset = 0

    while y_offset < total_height:
        # Cuộn đến vị trí hiện tại
        driver.execute_script(f"window.scrollTo(0, {y_offset});")
        time.sleep(1)  # Đợi trang tải
        screenshot = f"screenshot_{y_offset}.png"
        driver.save_screenshot(screenshot)
        images.append(screenshot)
        y_offset += viewport_height

    # Ghép ảnh
    stitched_image = Image.new("RGB", (driver.get_window_size()["width"], total_height))
    y_offset = 0

    for img_path in images:
        img = Image.open(img_path)
        stitched_image.paste(img, (0, y_offset))
        y_offset += img.size[1]

    stitched_image.save(file_path)
    print(f"📸 Ảnh toàn bộ trang đã lưu tại {file_path}")


def get_list_and_create_folder(
    driver,
    source_folder,
    create_folder_videos=False,
    create_docs_in_videos=False,
    create_folder_questions=False,
):
    try:
        div_element = driver.find_element(
            By.CSS_SELECTOR, ".sequence-navigation-tabs.d-flex.flex-grow-1"
        )  # Tìm thẻ div chứa link
        links = div_element.find_elements(By.TAG_NAME, "a")  # Lấy danh sách các thẻ <a>
    except Exception as e:
        print(e)
        links = driver.find_elements(By.TAG_NAME, "a")
    save_paths = create_sub_folder(
        driver,
        source_folder,
        create_folder_videos,
        create_docs_in_videos,
        create_folder_questions,
    )
    return links, save_paths


def save_for_recitation(driver, source_folder):
    links, save_paths = get_list_and_create_folder(driver, source_folder, True, True, False)

    for link, folder in zip(links, save_paths):
        print(f"Đang bấm vào: {link.get_attribute('title')}")
        # link.click()  # Click vào thẻ <a>

        iframe_element = driver.find_element(By.TAG_NAME, "iframe")
        driver.switch_to.frame(iframe_element)

        video_file_element = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, ".btn-link.video-sources.video-download-button")
            )
        )
        sub_rip_file_element = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.PARTIAL_LINK_TEXT, "Download SubRip (.srt) file")
            )
        )
        sub_file_element = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.PARTIAL_LINK_TEXT, "Download Text (.txt) file")
            )
        )
        download_files(
            video_file_element,
            sub_rip_file_element,
            sub_file_element,
            save_paths[folder],
        )
        driver.switch_to.default_content()
        save_screen_page(driver, save_paths[folder][VIDEO_FOLDER_PATH_KEY])
        
        next_button = driver.find_element(
            By.CSS_SELECTOR, ".next-btn.btn.btn-link"
        )
        
        next_button.click()  # Click vào thẻ <a>
        
            
def save_for_lecture(driver, source_folder):
    links, save_paths = get_list_and_create_folder(driver, source_folder, True, True, True)

    for link, folder in zip(links, save_paths):
        print(f"Đang bấm vào: {link.get_attribute('title')}")
        # item.click()

        # driver.get(link.get_attribute('href'))

        iframe_element = driver.find_element(By.TAG_NAME, "iframe")
        driver.switch_to.frame(iframe_element)
        
        # print("di vào day")

        video_file_element = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, ".btn-link.video-sources.video-download-button")
            )
        )
        sub_rip_file_element = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located(
                (By.PARTIAL_LINK_TEXT, "Download SubRip (.srt) file")
            )
        )
        sub_file_element = WebDriverWait(driver, 20).until(
            EC.presence_of_element_located(
                (By.PARTIAL_LINK_TEXT, "Download Text (.txt) file")
            )
        )
        download_files(
            video_file_element,
            sub_rip_file_element,
            sub_file_element,
            save_paths[folder],
        )
        driver.switch_to.default_content()
        save_screen_page(driver, save_paths[folder][VIDEO_FOLDER_PATH_KEY])
        
        save_screen_page(driver, save_paths[folder][QUESTION_FOLDER_PATH_KEY], "questions.png", overwrite=True)
        driver.execute_script("window.scrollTo(0, 0);")
        is_continue = input("Continue save answer file? (Y/N): ").lower() == 'y'
        if is_continue:
            save_screen_page(driver, save_paths[folder][QUESTION_FOLDER_PATH_KEY], "answers.png", overwrite=True)
        
        
        next_button = driver.find_element(
            By.CSS_SELECTOR, ".next-btn.btn.btn-link"
        )
        
        next_button.click()  # Click vào thẻ <a>
        
def save_for_question(driver, source_folder):
    links, save_paths = get_list_and_create_folder(driver, source_folder, False, False, True)
    for link, folder in zip(links, save_paths):
        print(f"Đang bấm vào: {link.get_attribute('title')}")
        # link.click()  # Click vào thẻ <a>
        is_continue = input("Continue save question file? (Y/N): ").lower() == 'y'
        if is_continue:
            save_screen_page(driver, save_paths[folder][QUESTION_FOLDER_PATH_KEY], "questions.png", overwrite=True)
        is_continue = input("Continue save answer file? (Y/N): ").lower() == 'y'
        if is_continue:
            save_screen_page(driver, save_paths[folder][QUESTION_FOLDER_PATH_KEY], "answers.png", overwrite=True)
        driver.execute_script("window.scrollTo(0, 0);")
        
        next_button = driver.find_element(
            By.CSS_SELECTOR, ".next-btn.btn.btn-link"
        )
        
        next_button.click()  # Click vào thẻ <a>
        

if __name__ == "__main__":
    options = webdriver.EdgeOptions()
    options.debugger_address = "localhost:9223"
    driver = webdriver.Edge(options=options)

    # save_for_recitation(driver, r"Financial Accounting\11 - Module 9- Banks\2 - Lecture 9")
    save_for_question(driver, r"Financial Accounting\12 - Preparing for the Exam\1 - Preparing for the Exam")
    # save_for_lecture(driver, r"Financial Accounting\10 - Module 8- Shareholders' Equity and Earnings Per Share\2 - Lecture 8")
    
    


# html_content = driver.page_source
# soup = BeautifulSoup(html_content, "lxml")
# div_element = soup.find("div", class_="sequence-navigation-tabs d-flex flex-grow-1")
# children = div_element.find_all(recursive=False)
# for i, child in enumerate(children):
# 		print(child.get("title"))
