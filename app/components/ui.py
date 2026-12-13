"""Thành phần giao diện dùng chung: CSS, tiêu đề trang, thẻ số liệu, thẻ phát hiện, theme Plotly."""
from html import escape
from pathlib import Path

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

# Bảng màu Soft Blue
PRIMARY, PRIMARY_DARK, PRIMARY_LIGHT, ACCENT = "#3979B8", "#2C6299", "#DCEAF8", "#8FB9DF"
TEXT, MUTED, BORDER, GRID = "#243B53", "#627D98", "#E6EFF6", "#EDF2F8"
NEG, MIX, NEU = "#C2584F", "#E3A35B", "#9FB3C8"
SENT_COLORS = {"Tích cực": PRIMARY, "Trung tính": NEU, "Trái chiều": MIX, "Tiêu cực": NEG}
SENT_ORDER = ["Tích cực", "Trung tính", "Trái chiều", "Tiêu cực"]
SAT_COLORS = {"Rất không hài lòng": NEG, "Không hài lòng": MIX, "Hài lòng": PRIMARY}
FONT = "Be Vietnam Pro, Inter, Segoe UI, sans-serif"

pio.templates["softblue"] = go.layout.Template(layout=dict(
    font=dict(family=FONT, color=TEXT, size=13),
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    colorway=[PRIMARY, ACCENT, "#5B8FC7", "#B7D2EC", MIX, NEG, NEU],
    xaxis=dict(gridcolor=GRID, zerolinecolor=BORDER, linecolor=BORDER, tickfont=dict(color=MUTED), title=dict(font=dict(color=MUTED, size=12))),
    yaxis=dict(gridcolor=GRID, zerolinecolor=BORDER, linecolor=BORDER, tickfont=dict(color=MUTED), title=dict(font=dict(color=MUTED, size=12))),
    margin=dict(l=8, r=8, t=44, b=8), title=dict(font=dict(size=14, color=TEXT), x=0.01, xanchor="left"),
    legend=dict(orientation="h", y=-0.18, x=0, font=dict(color=MUTED, size=12)),
    hoverlabel=dict(bgcolor="#fff", bordercolor=BORDER, font=dict(family=FONT, size=12, color=TEXT)),
    bargap=0.32))
pio.templates.default = "plotly_white+softblue"
PLOT_CONFIG = {"displayModeBar": False, "responsive": True}


def load_css():
    css = (Path(__file__).resolve().parents[1] / "assets" / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def brand():
    st.markdown('<div class="brand-row"><div class="brand-mark">CR</div><div><div class="brand-name">Customer Review Intelligence Platform</div>'
                '<div class="brand-tag">Phân tích phản hồi khách hàng bằng Machine Learning</div></div></div>', unsafe_allow_html=True)


def page_header(eyebrow, title, subtitle, scope=None):
    s = f'<div class="scope-note">ⓘ {escape(scope)}</div>' if scope else ""
    st.markdown(f'<div class="page-head"><div class="page-eyebrow">{escape(eyebrow)}</div><h1 class="page-title">{escape(title)}</h1>'
                f'<p class="page-sub">{escape(subtitle)}</p>{s}</div>', unsafe_allow_html=True)


def section(title, sub=None):
    s = f'<p class="section-sub">{escape(sub)}</p>' if sub else ""
    st.markdown(f'<div class="section"><h3 class="section-title">{escape(title)}</h3>{s}</div>', unsafe_allow_html=True)


def kpi(col, label, value, sub="", color=PRIMARY):
    col.markdown(f'<div class="card"><div class="kpi-bar" style="background:{color}"></div><div class="kpi-label">{escape(label)}</div>'
                 f'<div class="kpi-value">{escape(str(value))}</div><div class="kpi-sub">{escape(sub)}</div></div>', unsafe_allow_html=True)


def insight(col, number, title, text):
    col.markdown(f'<div class="card"><div class="insight"><div class="insight-num">{escape(number)}</div><div>'
                 f'<div class="insight-title">{escape(title)}</div><div class="insight-text">{escape(text)}</div></div></div></div>',
                 unsafe_allow_html=True)


def chart(fig, height=360):
    fig.update_layout(height=height)
    st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)


def badge(code, text):
    return f'<span class="badge b-{code}">{escape(text)}</span>'


def stars_html(n):
    n = int(n)
    return f'<span class="stars">{"★" * n}<span class="off">{"★" * (5 - n)}</span></span>'


def box(html, kind="info"):
    st.markdown(f'<div class="check {kind}">{html}</div>', unsafe_allow_html=True)


def footer():
    st.markdown('<div class="footer"><span>Customer Review Intelligence Platform</span>'
                '<span>Đồ án Khoa học dữ liệu ứng dụng</span></div>', unsafe_allow_html=True)


def satisfaction_from_stars(stars):
    """Mức độ hài lòng suy ra từ điểm sao, cùng cách chia nhóm như notebook: 1–2 sao, 3 sao, 4–5 sao."""
    stars = int(stars)
    return "Rất không hài lòng" if stars <= 2 else ("Không hài lòng" if stars == 3 else "Hài lòng")
