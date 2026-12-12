"""Customer Review Intelligence Platform - website phân tích review khách hàng (Streamlit + HTML/CSS + Plotly).
Chạy: streamlit run app/app.py"""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))   # để joblib tìm thấy text_utils / review_nlp

st.set_page_config(page_title="Customer Review Intelligence Platform", page_icon="🌿", layout="wide", initial_sidebar_state="expanded")

from components.ui import load_css  # noqa: E402
from views import analysis, dashboard, data_analysis, prediction  # noqa: E402

load_css()
PAGES = {"🏠  Dashboard": dashboard, "🔍  Review Prediction": prediction,
         "💬  Customer Review Analysis": analysis, "📦  Data Analysis": data_analysis}

with st.sidebar:
    st.markdown('<div class="brand"><div class="brand-logo">🌿</div><div><div class="brand-title">Customer Review Intelligence Platform</div>'
                '<div class="brand-sub">Phân tích review khách hàng</div></div></div>', unsafe_allow_html=True)
    page = st.radio("Điều hướng", list(PAGES), label_visibility="collapsed")
    st.markdown('<div class="side-note">Dữ liệu: Olist Brazilian E-Commerce (Kaggle), 2016–2018.<br>'
                'Mô hình: TF-IDF + Logistic Regression, huấn luyện trong notebook đồ án và nạp từ thư mục models/.</div>',
                unsafe_allow_html=True)

PAGES[page].render()
