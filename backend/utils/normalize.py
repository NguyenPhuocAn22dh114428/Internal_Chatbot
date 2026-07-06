from underthesea import text_normalize

def normalize_query(text: str) -> str:
    """
    Chuẩn hoá câu hỏi tiếng Việt:
    - Khôi phục dấu nếu không có
    - Chuẩn hoá khoảng trắng, ký tự đặc biệt
    """
    try:
        normalized = text_normalize(text)
        return normalized
    except Exception:
        # Nếu lỗi thì trả về text gốc, không block request
        return text