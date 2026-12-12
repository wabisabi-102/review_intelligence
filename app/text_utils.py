# CELL 0.4 - Hàm chuẩn hóa văn bản (lưu thành file để notebook và ứng dụng dùng chung)
import re

def normalize_text(t):
    """Chữ thường, bỏ URL, xuống dòng, số, dấu câu/ký tự đặc biệt, gọn khoảng trắng (giữ dấu tiếng Bồ Đào Nha)."""
    if t is None or (isinstance(t, float) and t != t):
        return ""
    t = str(t).lower().replace("\r", " ").replace("\n", " ")
    t = re.sub(r"https?://\S+|www\.\S+", " ", t)
    t = re.sub(r"\d+", " ", t)
    t = re.sub(r"[^\w\s]|_", " ", t)
    return re.sub(r"\s+", " ", t).strip()
