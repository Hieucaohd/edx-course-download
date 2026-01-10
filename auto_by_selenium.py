from selenium import webdriver
from bs4 import BeautifulSoup
import selenium
from selenium.webdriver.common.by import By
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from create_subfolder_from_html import (
    create_subfolder_from_html,
    VIDEO_FOLDER_PATH_KEY,
    QUESTION_FOLDER_PATH_KEY,
    SUB_FOLDER_PATH_KEY
)
import requests
import os
from selenium.webdriver.common.keys import Keys
from PIL import Image
from selenium.webdriver.common.action_chains import ActionChains
from concurrent.futures import ThreadPoolExecutor
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.edge.service import Service as EdgeService
from config import ConfigHtmlElementClass



def cancel_panel_advertisement(driver):
    try:
        cancel_button = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, ConfigHtmlElementClass.get_selenium_class(ConfigHtmlElementClass.CANCEL_ADVERTISEMENT_BUTTON_CLASS))
            )
        )
        
        cancel_button.click()
        print("Advertisement appear")
    except selenium.common.exceptions.TimeoutException:
        print("No advertisement appear")


def wrapper_click_always_show_button(driver, click_action: callable):
    try:
        click_action(driver)
    except Exception as e:
        print(f"Can not find {click_action.__name__} button, refresh")
        driver.refresh()
        cancel_panel_advertisement(driver)
        click_action(driver)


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


def download_video(video_file_elements, save_path):
    for i, video_file_element in enumerate(video_file_elements):
        video_file_url = video_file_element.get_attribute("href")
        file_path = os.path.join(save_path, f"video_{i + 1}.mp4")
        print(f"Downloading video {i + 1}")
        if os.path.exists(file_path):
            print("Video exists")
            return
        response = requests.get(video_file_url, stream=True)
        with open(file_path, "wb") as file:
            for chunk in response.iter_content(chunk_size=1024):
                file.write(chunk)


def download_sub_rip_file(sub_rip_file_elements, save_path):
    for i, sub_rip_file_element in enumerate(sub_rip_file_elements):
        sub_rip_file_url = sub_rip_file_element.get_attribute("href")
        file_path = os.path.join(save_path, f"subrip_{i + 1}.srt")
        print(f"Downloading sub rip file {i + 1}")
        if os.path.exists(file_path):
            print("sub rip file exists")
            return
        response = requests.get(sub_rip_file_url, stream=True)
        with open(file_path, "wb") as file:
            for chunk in response.iter_content(chunk_size=1024):
                file.write(chunk)


def download_sub_file(sub_file_elements, save_path):
    for i, sub_file_element in enumerate(sub_file_elements):
        sup_file_url = sub_file_element.get_attribute("href")
        file_path = os.path.join(save_path, f"sub_{i + 1}.txt")
        print(f"Downloading sup file {i + 1}")
        if os.path.exists(file_path):
            print("sub file text exists")
            return
        response = requests.get(sup_file_url, stream=True)
        with open(file_path, "wb") as file:
            for chunk in response.iter_content(chunk_size=1024):
                file.write(chunk)


def get_extension_file(href_file):
    mapping = {
        ".pdf": "pdf",
        ".ppt": "ppt",
        ".pptx": "pptx",
        ".doc": "doc",
        ".docx": "docx",
        ".zip": "zip",
        ".xlsx": "xlsx",
        ".csv": "csv",
        ".Rmd": "Rmd",
    }
    for ext, ext_name in mapping.items():
        if href_file.lower().endswith(ext):
            return ext_name

import os
from urllib.parse import urlparse

def download_slide_file_concurrent(i, slide_element, save_path):
    slide_file_url = slide_element.get_attribute("href")
    extension = get_extension_file(slide_file_url)
    file_name = slide_element.text
    if file_name.strip() == "here":
        file_name = file_name = os.path.splitext(os.path.basename(urlparse(slide_file_url).path))[0]
    file_path = os.path.join(save_path, f"{file_name}.{extension}")
    print(f"Downloading slide file {file_name}.{extension}")
    if os.path.exists(file_path):
        print("slide file text exists")
        return
    response = requests.get(slide_file_url, stream=True)
    with open(file_path, "wb") as file:
        for chunk in response.iter_content(chunk_size=1024):
            file.write(chunk)


def download_slide_file(slide_elements, save_path):
    with ThreadPoolExecutor(max_workers=10) as executor:
        for i, slide_element in enumerate(slide_elements):
            executor.submit(download_slide_file_concurrent, i, slide_element, save_path)


def download_files(
    video_file_elements, sub_rip_file_elements, sub_file_elements, save_info
):
    with ThreadPoolExecutor(max_workers=10) as executor:
        executor.submit(download_video, video_file_elements, save_info[VIDEO_FOLDER_PATH_KEY])
        executor.submit(download_sub_rip_file, sub_rip_file_elements, save_info[VIDEO_FOLDER_PATH_KEY])
        executor.submit(download_sub_file, sub_file_elements, save_info[VIDEO_FOLDER_PATH_KEY])
    # download_video(video_file_elements, save_info[VIDEO_FOLDER_PATH_KEY])
    # download_sub_rip_file(sub_rip_file_elements, save_info[VIDEO_FOLDER_PATH_KEY])
    # download_sup_file(sub_file_elements, save_info[VIDEO_FOLDER_PATH_KEY])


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
        screenshot = f"./tmp_screen_shot/screenshot_{y_offset}.png"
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
        os.remove(img_path)
        

    stitched_image.save(file_path)
    print(f"📸 Ảnh toàn bộ trang đã lưu tại {file_path}")

def scroll_to_start(driver):
    driver.execute_script("window.scrollTo(0, 0);")
    # time.sleep(1)  # Đợi trang tải


def get_sub_title_names(
    driver
):
    spans = driver.find_elements(
        By.CSS_SELECTOR, ConfigHtmlElementClass.get_selenium_class(ConfigHtmlElementClass.SPAN_SUB_TITLE_CLASS)
    )
    
    return [span.text.strip() for span in spans]


def expand_sub_title(driver):
    expand_button = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ConfigHtmlElementClass.get_selenium_class(ConfigHtmlElementClass.BUTTON_EXPAND_SUB_TITLE_PANEL))
        )
    )
    
    expand_button.click()


def get_list_and_create_folder(
    driver,
    source_folder,
    create_folder_videos=False,
    create_docs_in_videos=False,
    create_folder_questions=False,
):
    try:
        sub_titles = get_sub_title_names(driver)
        
        if len(sub_titles) == 0:
            raise Exception("No sub titles panel")
    except Exception as e:
        print("Can not find sub title panel, click expand")
        wrapper_click_always_show_button(driver, expand_sub_title)
        sub_titles = get_sub_title_names(driver)

    save_paths = create_sub_folder(
        driver,
        source_folder,
        create_folder_videos,
        create_docs_in_videos,
        create_folder_questions,
    )
    return sub_titles, save_paths


def get_video_download_element(driver):
    return WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located(
            (By.CSS_SELECTOR, ".btn-link.video-sources.video-download-button")
        )
    )


def get_sub_rip_download_element(driver):
    return WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located(
            (By.PARTIAL_LINK_TEXT, "Download SubRip (.srt) file")
        )
    )


def get_text_download_element(driver):
    return WebDriverWait(driver, 10).until(
        EC.presence_of_all_elements_located(
            (By.PARTIAL_LINK_TEXT, "Download Text (.txt) file")
        )
    )
    

def download_video_sub_rip_text(
    driver,
    save_paths,
    folder
):
    iframe_element = driver.find_element(By.TAG_NAME, "iframe")
    driver.switch_to.frame(iframe_element)

    video_file_element = get_video_download_element(driver)
    sub_rip_file_element = get_sub_rip_download_element(driver)
    sub_file_element = get_text_download_element(driver)
    download_files(
        video_file_element,
        sub_rip_file_element,
        sub_file_element,
        save_paths[folder],
    )
    driver.switch_to.default_content()


def click_next_button(driver):

    next_button = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, ConfigHtmlElementClass.get_selenium_class(ConfigHtmlElementClass.NEXT_BUTTON_CLASS))
        )
    )
    
    next_button.click()


def wrapper_click_next_button(driver):
    try:
        click_next_button(driver)
    except:
        print("Can not find next button, refresh")
        driver.refresh()
        cancel_panel_advertisement(driver)
        click_next_button(driver)


def save_for_welcome(driver, source_folder):
    """Save for welcome course"""
    cancel_panel_advertisement(driver)
    
    sub_titles, save_paths = get_list_and_create_folder(
            driver, 
            source_folder, 
            create_folder_videos=True, 
            create_docs_in_videos=True,
            create_folder_questions=False
        )

    for title, folder in zip(sub_titles, save_paths):
        print(f"Đang bấm vào: {title}")
        cancel_panel_advertisement(driver)

        try:
            download_video_sub_rip_text(
                driver,
                save_paths,
                folder
            )
        except Exception as e:
            # If we reach a page that has not video, sub rip, text, we need to 
            # refresh the page because driver usually can not interact with that 
            # kind of page
            print("Can not find video, sub rip, text, refresh")
            driver.refresh()
            WebDriverWait(driver, 20).until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, ConfigHtmlElementClass.get_selenium_class(ConfigHtmlElementClass.NEXT_BUTTON_BOTTOM_CLASS))
                )
            )
            cancel_panel_advertisement(driver)
            
        save_screen_page(driver, save_paths[folder][VIDEO_FOLDER_PATH_KEY])
        wrapper_click_always_show_button(driver, click_next_button)


def save_for_overview(driver, source_folder):
    """Save page 1 - Overview for each module"""
    cancel_panel_advertisement(driver)
    sub_titles, save_paths = get_list_and_create_folder(driver, source_folder, False, False, False)

    for title, folder in zip(sub_titles, save_paths):
        print(f"Đang bấm vào: {title}")
        cancel_panel_advertisement(driver)

        try:
            iframe_element = driver.find_element(By.TAG_NAME, "iframe")
            driver.switch_to.frame(iframe_element)
            all_links = driver.find_elements(
                By.XPATH, """//a[
                    b[
                        (
                            contains(text(), 'Module') 
                            and (
                                contains(text(), 'Slides') or 
                                contains(text(), 'Notes') or 
                                contains(text(), 'Code') or
                                contains(text(), 'R') or
                                contains(text(), 'Output') or
                                contains(text(), 'Spartan Case') or
                                contains(text(), 'Data')
                                
                            )
                        ) or 
                        contains(text(), 'Reading List') or 
                        contains(text(), 'Spartan Case') or 
                        contains(text(), 'Hertz Case') or 
                        contains(text(), 'Amazon Case') or 
                        contains(text(), 'AT&T Case') or 
                        contains(text(), 'Case') or 
                        contains(text(), 'here')
                    ]
                ]"""
            )

            download_slide_file(all_links, save_paths[folder][SUB_FOLDER_PATH_KEY])
            driver.switch_to.default_content()
            save_screen_page(driver, save_paths[folder][SUB_FOLDER_PATH_KEY])
            wrapper_click_always_show_button(driver, click_next_button)
        except Exception as e:
            print(f"========================= ERROR =========================")
            print(e)


def save_for_lecture(driver, source_folder):
    """Save page 2 - Lecture for each module"""
    cancel_panel_advertisement(driver)
    sub_titles, save_paths = get_list_and_create_folder(driver, source_folder, True, True, True)

    for title, folder in zip(sub_titles, save_paths):
        print(f"Đang bấm vào: {title}")
        cancel_panel_advertisement(driver)

        try:
            download_video_sub_rip_text(
                driver,
                save_paths,
                folder
            )
            save_screen_page(driver, save_paths[folder][VIDEO_FOLDER_PATH_KEY])
            
            save_screen_page(driver, save_paths[folder][QUESTION_FOLDER_PATH_KEY], "questions.png", overwrite=True)
            scroll_to_start(driver)
            is_continue = input("Continue save answer file? (Y/N): ").lower() == 'y'
            if is_continue:
                save_screen_page(driver, save_paths[folder][QUESTION_FOLDER_PATH_KEY], "answers.png", overwrite=True)
        except Exception as e:
            print(f"========================= ERROR =========================")
            print(e)
        
        wrapper_click_always_show_button(driver, click_next_button)


def save_for_recitation(driver, source_folder):
    """Save page 3 - Recitation for each module"""
    cancel_panel_advertisement(driver)
    sub_titles, save_paths = get_list_and_create_folder(driver, source_folder, True, True, False)

    for title, folder in zip(sub_titles, save_paths):
        print(f"Đang bấm vào: {title}")
        cancel_panel_advertisement(driver)

        try:
            download_video_sub_rip_text(
                driver,
                save_paths,
                folder
            )
            save_screen_page(driver, save_paths[folder][VIDEO_FOLDER_PATH_KEY])
            wrapper_click_always_show_button(driver, click_next_button)
        except Exception as e:
            print(f"========================= ERROR =========================")
            print(e)


def save_for_question(driver, source_folder):
    """Save page 4 - Problem Set for each module"""
    cancel_panel_advertisement(driver)
    
    sub_titles, save_paths = get_list_and_create_folder(driver, source_folder, False, False, True)
    for title, folder in zip(sub_titles, save_paths):
        print(f"Đang bấm vào: {title}")
        cancel_panel_advertisement(driver)
        
        # First, capture all question
        is_continue = input("Continue save question file? (Y/N): ").lower() == 'y'
        if is_continue:
            save_screen_page(driver, save_paths[folder][QUESTION_FOLDER_PATH_KEY], "questions.png", overwrite=True)
        
        scroll_to_start(driver)
        # You need to expand the answer for all question after capture all question
        is_continue = input("Now you need to expand all the answer, Continue save answer file? (Y/N): ").lower() == 'y'
        if is_continue:
            save_screen_page(driver, save_paths[folder][QUESTION_FOLDER_PATH_KEY], "answers.png", overwrite=True)
        scroll_to_start(driver)
        
        wrapper_click_always_show_button(driver, click_next_button)


def generate_driver(option):
    os.makedirs("./tmp_screen_shot", exist_ok=True)
    if option == "chrome":
        options = webdriver.ChromeOptions()
        options.debugger_address = "localhost:9222"
        driver_path = ChromeDriverManager().install()
        # webdriver-manager sometimes returns a metadata file path; extract the actual executable
        if not driver_path.endswith('.exe'):
            driver_path = os.path.join(os.path.dirname(driver_path), 'chromedriver.exe')
        print(f"DEBUG: ChromeDriver path: {driver_path}")
        if os.path.exists(driver_path):
            print(f"DEBUG: Driver exists, size: {os.path.getsize(driver_path)} bytes")
        return webdriver.Chrome(
            service=ChromeService(driver_path),
            options=options
        )
    elif option == "edge":
        options = webdriver.EdgeOptions()
        options.debugger_address = "localhost:9223"
        driver_path = EdgeChromiumDriverManager().install()
        # webdriver-manager sometimes returns a metadata file path; extract the actual executable
        if not driver_path.endswith('.exe'):
            driver_path = os.path.join(os.path.dirname(driver_path), 'msedgedriver.exe')
        print(f"DEBUG: EdgeDriver path: {driver_path}")
        if os.path.exists(driver_path):
            print(f"DEBUG: Driver exists, size: {os.path.getsize(driver_path)} bytes")
        return webdriver.Edge(
            service=EdgeService(driver_path),
            options=options
        )


if __name__ == "__main__":
    driver = generate_driver("chrome")

    # save_for_welcome(driver, r"Derivatives Markets Advanced Modeling and Strategies\1 - Welcome\1 - Program Overview")
    
    # This for each module
    # save_for_overview(driver, r"Derivatives Markets Advanced Modeling and Strategies\12 - Module 10- Securitization\1 - Overview")
    # save_for_lecture(driver, r"Derivatives Markets Advanced Modeling and Strategies\12 - Module 10- Securitization\2 - Lecture")
    # save_for_recitation(driver, r"Derivatives Markets Advanced Modeling and Strategies\12 - Module 10- Securitization\3 - Recitation")
    # save_for_question(driver, r"Derivatives Markets Advanced Modeling and Strategies\6 - Module 4- Options Strategies and Pricing Basics\4 - Problem Set 4 (8 Questions)")


