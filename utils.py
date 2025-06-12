import re

def clean_folder_name(name: str) -> str:
    """
    Làm sạch tên folder để tương thích với Windows:
    - Loại bỏ các ký tự không hợp lệ: <>:"/\\|?*\n\t
    - Chỉ giữ lại chữ cái, số, dấu gạch ngang, gạch dưới và khoảng trắng
    - Loại bỏ khoảng trắng dư thừa ở đầu và cuối, cũng như lặp lại
    """
    # Loại bỏ các ký tự không hợp lệ cho Windows
    name = re.sub(r'[<>:"/\\|?*\n\r\t]', '', name)
    
    # Loại bỏ các ký tự đặc biệt khác ngoài chữ, số, khoảng trắng, "-", "_"
    name = re.sub(r'[^\w\s\-_]', '', name)
    
    # Rút gọn khoảng trắng (thành 1 dấu cách) và xóa khoảng trắng đầu/cuối
    name = re.sub(r'\s+', ' ', name).strip()
    
    return name

  