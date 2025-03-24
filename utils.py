import re

def clean_folder_name(name: str) -> str:
    """
    Loại bỏ các ký tự đặc biệt trong tên folder, chỉ giữ lại chữ, số, '-', '_', và khoảng trắng.
    
    :param name: Tên folder cần làm sạch
    :return: Tên folder đã được làm sạch
    """
    return re.sub(r'[^\w\s\-_]', '', name)
  