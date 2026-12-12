"""Thành phần giao diện dùng chung: CSS, banner, thẻ KPI, tiêu đề mục, theme Plotly."""
from html import escape
from pathlib import Path

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

MINT, MINT_DARK, MINT_DEEP, MINT_LIGHT = "#3EB489", "#1F7A5C", "#145A44", "#E7F6EF"
CREAM, BEIGE, RED, AMBER, GREY = "#FBF7EF", "#F2EADB", "#D9665B", "#E0A23B", "#9AA8A3"
SENT_COLORS = {"Tích cực": MINT, "Trái chiều": AMBER, "Trung tính": GREY, "Tiêu cực": RED}

pio.templates["mint"] = go.layout.Template(layout=dict(
    font=dict(family="Inter, Segoe UI, sans-serif", color="#1E3A33", size=13),
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    colorway=[MINT, MINT_DARK, "#7FD3B2", AMBER, RED, "#5B8C7E", "#B9D8CB"],
    xaxis=dict(gridcolor="#EEF4F1", zerolinecolor="#DDE9E4"), yaxis=dict(gridcolor="#EEF4F1", zerolinecolor="#DDE9E4"),
    margin=dict(l=10, r=10, t=50, b=10), title=dict(font=dict(size=15, color=MINT_DEEP), x=0.01),
    legend=dict(orientation="h", y=-0.15), hoverlabel=dict(bgcolor="#fff", font_size=12)))
pio.templates.default = "plotly_white+mint"


def load_css():
    css = (Path(__file__).resolve().parents[1] / "assets" / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def hero(title, subtitle, pill=None):
    p = f'<div class="pill">{escape(pill)}</div>' if pill else ""
    st.markdown(f'<div class="hero">{p}<h1>{escape(title)}</h1><p>{escape(subtitle)}</p></div>', unsafe_allow_html=True)


def kpi(col, label, value, sub="", icon=""):
    col.markdown(f'<div class="card"><div class="kpi-icon">{icon}</div><div class="kpi-label">{escape(label)}</div>'
                 f'<div class="kpi-value">{escape(str(value))}</div><div class="kpi-sub">{escape(sub)}</div></div>', unsafe_allow_html=True)


def section(title):
    st.markdown(f'<div class="section-title">{escape(title)}</div>', unsafe_allow_html=True)


def chart(fig, height=380):
    fig.update_layout(height=height)
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def badge(code, text):
    return f'<span class="badge b-{code}">{escape(text)}</span>'


def chip(polarity, text, conf=None):
    c = f" <small>{conf:.0%}</small>" if conf is not None else ""
    icon = "👍" if polarity == "POS" else "👎"
    return f'<span class="chip {polarity}">{icon} {escape(text)}{c}</span>'


def quote(text, meta=""):
    st.markdown(f'<div class="quote">“{escape(str(text))}”<div class="meta">{escape(meta)}</div></div>', unsafe_allow_html=True)


def note(text, kind="info"):
    st.markdown(f'<div class="{"warn-box" if kind == "warn" else "info-box"}">{text}</div>', unsafe_allow_html=True)
