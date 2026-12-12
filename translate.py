"""Nhận diện ngôn ngữ (Bồ Đào Nha / Việt / Anh) và dịch sang tiếng Bồ Đào Nha bằng deep-translator (không cần API key).
Thử Google Translate trước, nếu bị giới hạn thì chuyển sang MyMemory."""
import re

VI_CHARS = set("ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ")
PT_HINTS = {"não", "nao", "produto", "entrega", "recebi", "chegou", "muito", "prazo", "loja", "ótimo", "otimo", "comprei",
            "veio", "bom", "mas", "que", "com", "para", "uma", "está", "foi", "recomendo", "ainda", "pedido"}
EN_HINTS = {"the", "and", "product", "delivery", "was", "is", "not", "very", "good", "bad", "arrived", "late", "but",
            "received", "it", "my", "i", "great", "quality", "seller", "package", "would", "recommend", "item"}
VI_HINTS = {"sản", "phẩm", "giao", "hàng", "không", "rất", "tốt", "nhưng", "chậm", "đóng", "gói", "người", "bán", "và"}
LANG_NAMES = {"pt": "Tiếng Bồ Đào Nha", "vi": "Tiếng Việt", "en": "Tiếng Anh"}


def detect_language(text):
    """Quy tắc đơn giản, đủ cho 3 ngôn ngữ của website: chữ cái riêng của tiếng Việt, rồi đếm từ đặc trưng."""
    t = str(text).lower()
    if sum(c in VI_CHARS for c in t) >= 2:
        return "vi"
    words = re.findall(r"[a-zà-ÿ]+", t)
    scores = {"pt": sum(w in PT_HINTS for w in words), "en": sum(w in EN_HINTS for w in words), "vi": sum(w in VI_HINTS for w in words)}
    if max(scores.values()) == 0:
        try:
            from langdetect import DetectorFactory, detect
            DetectorFactory.seed = 0
            d = detect(t)
            return d if d in LANG_NAMES else "pt"
        except Exception:
            return "pt"
    return max(scores, key=scores.get)


MYMEMORY_CODES = {"vi": "vi-VN", "en": "en-GB", "pt": "pt-BR"}


def to_portuguese(text, source="auto"):
    """Trả về (bản dịch, thông báo lỗi). Mọi dịch vụ đều lỗi -> bản dịch None để giao diện báo và cho dùng tiếng Bồ Đào Nha."""
    text = str(text)[:2000]
    errors = []
    try:
        from deep_translator import GoogleTranslator
        out = GoogleTranslator(source=source, target="pt").translate(text)
        if out:
            return out, None
    except Exception as e:  # dịch vụ miễn phí có thể bị giới hạn hoặc mất mạng
        errors.append(f"Google: {type(e).__name__}")
    try:
        from deep_translator import MyMemoryTranslator
        src = MYMEMORY_CODES.get(source if source != "auto" else detect_language(text), "en-GB")
        out = MyMemoryTranslator(source=src, target="pt-BR").translate(text[:450])   # MyMemory giới hạn ~500 ký tự/lần
        if out:
            return out, None
    except Exception as e:
        errors.append(f"MyMemory: {type(e).__name__}")
    return None, f"Không dịch được ({', '.join(errors) or 'không có kết quả'}). Bạn có thể nhập review bằng tiếng Bồ Đào Nha."
