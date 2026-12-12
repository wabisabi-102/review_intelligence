"""Nạp mô hình đã huấn luyện (không huấn luyện lại) và các hàm dự đoán dùng cho website."""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

import review_nlp as rn
from text_utils import normalize_text

ROOT = Path(__file__).resolve().parents[2]
MODEL_DIR = ROOT / "models"
DATA_DIR = ROOT / "app" / "data"
STAR_LABELS = {0: "Rất không hài lòng (1-2 sao)", 1: "Không hài lòng (3 sao)", 2: "Hài lòng (4-5 sao)"}


@st.cache_resource(show_spinner="Đang nạp mô hình...")
def load_models():
    cfg = json.loads((MODEL_DIR / "review_model_config.json").read_text(encoding="utf-8"))
    analyzer = rn.ReviewAnalyzer(joblib.load(MODEL_DIR / "sentiment_model.joblib"),
                                 joblib.load(MODEL_DIR / "aspect_model.joblib"),
                                 cfg["aspect_thresholds"],
                                 joblib.load(MODEL_DIR / "polarity_model.joblib"),
                                 list(cfg["aspects"]))
    star = joblib.load(MODEL_DIR / "final_model.joblib")
    star_pipe = star["pipeline"] if isinstance(star, dict) else star
    meta_path = MODEL_DIR / "model_metadata.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    return analyzer, star_pipe, cfg, meta


def star_group(star_pipe, texts):
    clean = [normalize_text(t) for t in texts]
    P = np.asarray(star_pipe.predict_proba(clean), dtype=float)
    return P.argmax(1), P


def analyze_one(text, stars=None):
    analyzer, star_pipe, _, _ = load_models()
    res = analyzer.analyze(text, stars)
    g, P = star_group(star_pipe, [text])
    res["star_group"] = int(g[0]); res["star_proba"] = P[0].tolist()
    return res


def analyze_table(texts, stars=None):
    analyzer, star_pipe, _, _ = load_models()
    out = rn.analyze_many(analyzer, texts, stars)
    g, _ = star_group(star_pipe, texts)
    rows = []
    for k, (t, r) in enumerate(zip(texts, out)):
        rows.append({"review": t, "so_sao": None if stars is None else stars[k],
                     "cam_xuc": rn.SENT_LABELS[r["sentiment"]],
                     "do_tin_cay": round(max(r["proba"].values()), 3),
                     "khia_canh": "; ".join(f"{rn.ASPECTS[a]} ({'+' if v == 'POS' else '−'})" for a, v in r["aspects"].items()),
                     "nhom_sao_du_doan": STAR_LABELS[int(g[k])],
                     "canh_bao": r["warning"] or ""})
    return pd.DataFrame(rows)


@st.cache_data
def read_data(name):
    p = DATA_DIR / name
    if not p.exists():
        return None
    if p.suffix == ".json":
        return json.loads(p.read_text(encoding="utf-8"))
    return pd.read_csv(p, encoding="utf-8-sig")
