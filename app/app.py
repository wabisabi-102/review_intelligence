"""Customer Review Intelligence Platform - ứng dụng phân tích phản hồi khách hàng (Streamlit + Plotly).
Chạy: streamlit run app/app.py"""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))   # để joblib tìm thấy text_utils / review_nlp

st.set_page_config(page_title="Customer Review Intelligence Platform", page_icon="📊", layout="wide",
                   initial_sidebar_state="collapsed")

from components.ui import brand, footer, load_css  # noqa: E402
from views import dashboard, analysis, prediction  # noqa: E402

load_css()
pages = [   # trang ứng dụng mô hình đặt đầu tiên (trọng tâm Câu 4)
    st.Page(prediction.render, title="Phân tích review", icon=":material/rate_review:", url_path="phan-tich-review", default=True),
    st.Page(dashboard.render, title="Tổng quan", icon=":material/space_dashboard:", url_path="tong-quan"),
    st.Page(analysis.render, title="Phân tích phản hồi", icon=":material/insights:", url_path="phan-tich-phan-hoi"),
]
nav = st.navigation(pages, position="top")
brand()
nav.run()
footer()
