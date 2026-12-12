# CELL 3.8.0 - Module phân tích nội dung review (dùng chung cho notebook và website)
"""Phân tích nội dung review: cảm xúc theo văn bản, khía cạnh (multi-label), cảm xúc theo khía cạnh, kiểm tra nhất quán với số sao.
Dùng chung cho notebook và website."""
import re
import unicodedata

import numpy as np
from scipy import sparse
from sklearn.base import BaseEstimator, TransformerMixin

from text_utils import normalize_text

SENT_LABELS = {"POS": "Tích cực", "NEG": "Tiêu cực", "NEU": "Trung tính", "MIX": "Trái chiều"}
ASPECTS = {
    "PROD": "Chất lượng sản phẩm",
    "SHIP": "Giao hàng & thời gian",
    "PACK": "Đóng gói & tình trạng khi nhận",
    "SELL": "Người bán & CSKH",
    "REFUND": "Hoàn tiền & đổi trả",
    "DESC": "Không đúng mô tả / giao sai",
    "MISS": "Giao thiếu sản phẩm",
}

# Từ khóa (viết không dấu, so khớp trên văn bản đã bỏ dấu) - dùng làm baseline và để tách câu theo khía cạnh
LEXICON = {
    "PROD": ["produto", "qualidade", "material", "funciona", "funcionando", "defeito", "quebr", "otimo produto",
             "bom produto", "excelente produto", "tecido", "acabamento", "durav", "bonit", "lindo", "linda",
             "perfeito", "perfeita", "gostei", "adorei", "amei", "fragil", "ruim", "pessim", "nao presta", "estrag"],
    "SHIP": ["entrega", "entregue", "chegou", "chegaram", "prazo", "atras", "demor", "rapid", "antes do prazo",
             "recebi", "nao recebi", "ainda nao", "correio", "transportadora", "frete", "envio", "enviad", "rastre"],
    "PACK": ["embalagem", "embalad", "caixa", "amassad", "danificad", "avariad", "veio quebrado", "chegou quebrado",
             "lacrad", "bem embalado", "protegid"],
    "SELL": ["vendedor", "loja", "atendimento", "contato", "resposta", "respond", "suporte", "sac", "lannister",
             "parceiro", "empresa", "comunica", "retorno"],
    "REFUND": ["reembols", "estorno", "estorn", "devolu", "devolv", "dinheiro de volta", "troca", "trocar",
               "cancel", "ressarc", "meu dinheiro"],
    "DESC": ["diferente", "nao corresponde", "nao condiz", "errad", "outro produto", "descricao", "anuncio",
             "foto", "cor errada", "tamanho errado", "modelo", "nao e o mesmo", "falsificad", "original"],
    "MISS": ["faltou", "faltando", "falta", "apenas um", "apenas 1", "so um", "so 1", "somente um", "somente 1",
             "metade", "incompleto", "nao veio", "veio so", "so veio", "veio apenas", "so chegou um", "so chegou 1",
             "recebi apenas", "recebi somente", "dos dois", "das duas", "outra parte", "segundo produto", "unidades",
             "recebi so", "so recebi"],
}

POS_WORDS = ["otimo", "otima", "excelente", "bom", "boa", "perfeito", "perfeita", "recomendo", "gostei", "adorei",
             "amei", "satisfeit", "rapid", "lindo", "linda", "maravilh", "parabens", "top", "show", "super", "nota 10",
             "bem embalado", "antes do prazo", "no prazo", "qualidade boa", "boa qualidade", "confiavel", "obrigad"]
NEG_WORDS = ["nao recebi", "pessim", "ruim", "horrivel", "defeito", "quebr", "atras", "demor", "nao recomendo",
             "decepcion", "insatisfeit", "problema", "danificad", "errad", "falt", "nunca", "lixo", "pior",
             "nao funciona", "nao chegou", "ainda nao", "absurdo", "descaso", "enganad", "fraude", "nao veio"]

CONTRAST = r"\b(mas|porem|porém|entretanto|contudo|todavia|so que|só que|no entanto|apesar)\b"


def strip_accents(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def plain(t):
    """Văn bản chuẩn hóa + bỏ dấu (để so khớp từ khóa)."""
    return strip_accents(normalize_text(t))


def split_clauses(text):
    """Tách review thành các mệnh đề theo dấu câu và liên từ đối lập (mas, porém...)."""
    t = " " + str(text) + " "
    parts = re.split(r"[.!?;\n]+|,|" + CONTRAST, t, flags=re.IGNORECASE)
    out = [p.strip() for p in parts if p and p.strip() and not re.fullmatch(CONTRAST, p.strip(), flags=re.IGNORECASE)]
    return [p for p in out if len(plain(p)) >= 3] or [str(text)]


def clause_max_proba(aspect_model, texts):
    """Xác suất khía cạnh = max(xác suất của cả review, của từng mệnh đề) -> bắt được khía cạnh chỉ nằm trong một mệnh đề."""
    texts = [str(t) for t in texts]
    allc, owner = [], []
    for i, t in enumerate(texts):
        cl = split_clauses(t)
        if len(cl) > 1:
            allc += cl; owner += [i] * len(cl)
    P = np.asarray(aspect_model.predict_proba(texts), dtype=float)
    if allc:
        CP = np.asarray(aspect_model.predict_proba(allc), dtype=float)
        for k, i in enumerate(owner):
            P[i] = np.maximum(P[i], CP[k])
    return P


def lexicon_aspects(text):
    p = " " + plain(text) + " "
    return {a: int(any(k in p for k in kws)) for a, kws in LEXICON.items()}


def lexicon_sentiment(text):
    p = " " + plain(text) + " "
    pos = sum(k in p for k in POS_WORDS)
    neg = sum(k in p for k in NEG_WORDS)
    if pos and neg:
        return "MIX"
    if pos:
        return "POS"
    if neg:
        return "NEG"
    return "NEU"


class LexiconFlags(BaseEstimator, TransformerMixin):
    """Đặc trưng nhị phân: review có chứa từ khóa của từng khía cạnh hay không (7 cột)."""

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        return sparse.csr_matrix([[v for v in lexicon_aspects(t).values()] for t in X], dtype=float)


class StarFeatures(BaseEstimator, TransformerMixin):
    """Học chuyển giao: dùng xác suất 3 nhóm của mô hình số sao (Câu 3, học từ 32 nghìn review) làm đặc trưng.
    Đầu vào vẫn chỉ là văn bản; nhãn huấn luyện vẫn là nhãn gán tay theo nội dung."""

    def __init__(self, star_model=None):
        self.star_model = star_model

    def __sklearn_clone__(self):
        return self          # giữ nguyên mô hình số sao đã huấn luyện khi Pipeline/CV clone

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        return sparse.csr_matrix(self.star_model.predict_proba([normalize_text(t) for t in X]))


class ReviewAnalyzer:
    """Ghép 3 mô hình: sentiment tổng thể, khía cạnh multi-label, cảm xúc mệnh đề (POS/NEG) cho từng khía cạnh."""

    def __init__(self, sent_model, aspect_model, aspect_thresholds, polarity_model, aspect_names=None):
        self.sent_model = sent_model
        self.aspect_model = aspect_model
        self.thr = dict(aspect_thresholds)
        self.pol_model = polarity_model
        self.aspects = list(aspect_names or ASPECTS)

    def aspect_proba(self, texts):
        return np.asarray(self.aspect_model.predict_proba(list(texts)))

    def detect_aspects(self, text):
        p = clause_max_proba(self.aspect_model, [text])[0]
        found = {a: float(p[i]) for i, a in enumerate(self.aspects) if p[i] >= self.thr[a]}
        return found, {a: float(p[i]) for i, a in enumerate(self.aspects)}

    def clause_polarity(self, clause):
        pr = self.pol_model.predict_proba([clause])[0]
        cls = list(self.pol_model.classes_)
        return cls[int(np.argmax(pr))], float(np.max(pr))

    def aspect_sentiment(self, text, found):
        """Gán mỗi khía cạnh với các mệnh đề nhắc tới nó (ưu tiên từ khóa, nếu không có thì mệnh đề có xác suất khía cạnh cao nhất)."""
        clauses = split_clauses(text)
        res = {}
        if not found:
            return res, clauses
        P = self.aspect_proba(clauses)
        for a in found:
            j = self.aspects.index(a)
            idx = [i for i, c in enumerate(clauses) if lexicon_aspects(c)[a]]
            if not idx:
                idx = [int(np.argmax(P[:, j]))]
            pols = [self.clause_polarity(clauses[i]) for i in idx]
            score = sum((1 if lab == "POS" else -1) * pr for lab, pr in pols)
            res[a] = {"polarity": "POS" if score > 0 else "NEG", "clauses": [clauses[i] for i in idx],
                      "confidence": float(np.mean([pr for _, pr in pols]))}
        return res, clauses

    def overall(self, text, aspect_res):
        proba = dict(zip(self.sent_model.classes_, self.sent_model.predict_proba([text])[0]))
        return combine_overall(proba, [v["polarity"] for v in aspect_res.values()]), proba

    def analyze(self, text, stars=None):
        found, all_p = self.detect_aspects(text)
        asp, clauses = self.aspect_sentiment(text, found)
        label, proba = self.overall(text, asp)
        warn = consistency_warning(label, proba, stars)
        return {"text": text, "stars": stars, "sentiment": label, "sentiment_vi": SENT_LABELS[label],
                "sentiment_proba": {k: float(v) for k, v in proba.items()}, "aspects": asp,
                "aspect_proba": all_p, "clauses": clauses, "warning": warn}


def analyze_many(an, texts, stars=None, batch=5000):
    """Phân tích nhanh nhiều review (gom dự đoán theo lô). Trả về list dict gọn: sentiment, proba, aspects {a: POS/NEG}, warning."""
    texts = [str(t) for t in texts]
    out = []
    for s in range(0, len(texts), batch):
        T = texts[s:s + batch]
        SP = an.sent_model.predict_proba(T); scls = list(an.sent_model.classes_)
        AP = an.aspect_proba(T)
        clauses, owner = [], []
        for i, t in enumerate(T):
            for c in split_clauses(t):
                clauses.append(c); owner.append(i)
        CP = an.aspect_proba(clauses)
        for k, i in enumerate(owner):
            AP[i] = np.maximum(AP[i], CP[k])
        PP = an.pol_model.predict_proba(clauses) if clauses else np.zeros((0, 2)); pcls = list(an.pol_model.classes_)
        by_rev = {}
        for k, i in enumerate(owner):
            by_rev.setdefault(i, []).append(k)
        for i, t in enumerate(T):
            proba = dict(zip(scls, SP[i]))
            asp = {}
            for j, a in enumerate(an.aspects):
                if AP[i, j] < an.thr[a]:
                    continue
                ks = by_rev.get(i, [])
                hit = [k for k in ks if lexicon_aspects(clauses[k])[a]] or ([max(ks, key=lambda k: CP[k, j])] if ks else [])
                score = sum((PP[k, pcls.index("POS")] - PP[k, pcls.index("NEG")]) for k in hit)
                asp[a] = "POS" if score > 0 else "NEG"
            label = combine_overall(proba, list(asp.values()))
            st = None if stars is None else stars[s + i]
            out.append({"sentiment": label, "proba": proba, "aspects": asp, "warning": consistency_warning(label, proba, st)})
    return out


def combine_overall(proba, aspect_pols, keep=0.7):
    """Cảm xúc tổng thể = mô hình cảm xúc, điều chỉnh bởi cảm xúc các khía cạnh:
    khía cạnh vừa khen vừa chê -> Trái chiều; các khía cạnh cùng một chiều mà mô hình không chắc (< 0.7) -> theo khía cạnh."""
    label = max(proba, key=proba.get)
    pols = set(aspect_pols)
    if len(pols) == 2:
        return "MIX"
    if pols == {"NEG"} and label in ("POS", "MIX") and proba[label] < keep:
        return "NEG"
    if pols == {"POS"} and label in ("NEG", "MIX") and proba[label] < keep:
        return "POS"
    return label


def consistency_warning(label, proba, stars):
    """Cảnh báo khi số sao và cảm xúc văn bản trái ngược nhau."""
    if stars is None or (isinstance(stars, float) and np.isnan(stars)):
        return None
    stars = int(stars)
    if stars >= 4 and label == "NEG":
        return f"Cho {stars} sao nhưng nội dung tiêu cực"
    if stars <= 2 and label == "POS":
        return f"Cho {stars} sao nhưng nội dung tích cực"
    if stars <= 2 and label == "MIX":
        return f"Cho {stars} sao nhưng nội dung có cả khen và chê"
    return None
