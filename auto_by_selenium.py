
# cd 'C:\Program Files\Google\Chrome\Application'
# .\chrome.exe --remote-debugging-port=9222 --user-data-dir="C:\selenium\ChromeProfile"

# from selenium import webdriver

# # Tạo tùy chọn để kết nối vào Chrome đã chạy ở cổng 9222
# options = webdriver.ChromeOptions()
# options.debugger_address = "localhost:9222"

# # Khởi động Selenium với trình duyệt đang mở
# driver = webdriver.Chrome(options=options)

# # Kiểm tra bằng cách mở một trang web
# driver.get("https://www.google.com")

# print("Selenium đã kết nối thành công với trình duyệt đang chạy!")



from selenium import webdriver
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# Kết nối với Chrome đang mở (đã bật remote-debugging)
# options = webdriver.ChromeOptions()
# options.debugger_address = "localhost:9222"
# driver = webdriver.Chrome(options=options)

options = webdriver.EdgeOptions()
options.debugger_address = 'localhost:9223'
driver = webdriver.Edge(options=options)


div_element = driver.find_element(By.CSS_SELECTOR, ".sequence-navigation-tabs.d-flex.flex-grow-1")  # Tìm thẻ div chứa link

links = div_element.find_elements(By.TAG_NAME, "a")  # Lấy danh sách các thẻ <a>

for link in links:
    print(f"Đang bấm vào: {link.get_attribute('title')}")
    link.click()  # Click vào thẻ <a>
    
    iframe_element = driver.find_element(By.TAG_NAME, "iframe")
    driver.switch_to.frame(iframe_element)
    
    # WebDriverWait(driver, 10).until(
    #     EC.visibility_of_element_located((By.XPATH, "//a[contains(text(), 'Download video file')]"))
    # )
    # WebDriverWait(driver, 30).until(lambda d: d.execute_script("return document.readyState") == "complete")
    a = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, ".btn-link.video-sources.video-download-button"))
    )
    print(a.text)
    driver.switch_to.default_content()
    # time.sleep(10)  # Chờ 2 giây để trang tải xong (tùy chỉnh thời gian nếu cần)




# html_content = driver.page_source
# soup = BeautifulSoup(html_content, "lxml")
# div_element = soup.find("div", class_="sequence-navigation-tabs d-flex flex-grow-1")
# children = div_element.find_all(recursive=False)
# for i, child in enumerate(children):
# 		print(child.get("title"))
