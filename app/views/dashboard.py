import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from components.ui import MINT, RED, SENT_COLORS, chart, hero, kpi, section
from utils.model import read_data


def render():
    hero("Tổng quan review khách hàng", "Cảm xúc theo nội dung review, các khía cạnh khách hàng nhắc tới và mức độ khen/chê "
         "cho từng khía cạnh trên toàn bộ review có lời bình của Olist.", pill="Dashboard")
    ov = read_data("overview.json")
    sent = read_data("sentiment_dist.csv")
    asp = read_data("aspect_stats.csv")
    if ov is None or sent is None or asp is None:
        st.error("Thiếu dữ liệu trong app/data. Hãy chạy Cell 3.8.9 trong notebook rồi đóng gói lại.")
        return
    c = st.columns(5)
    kpi(c[0], "Tổng số review", f"{ov['n_reviews_total']:,}", f"{ov['n_reviews_text']:,} review có lời bình", "📝")
    kpi(c[1], "Điểm sao trung bình", f"{ov['avg_star']:.2f} ★", "thang 1–5", "⭐")
    kpi(c[2], "Nội dung tiêu cực", f"{ov['pct_negative_text']:.1f}%", "theo văn bản, không theo sao", "👎")
    kpi(c[3], "Nội dung trái chiều", f"{ov['pct_mixed_text']:.1f}%", "vừa khen vừa chê", "⚖️")
    kpi(c[4], "Sao trái ngược nội dung", f"{ov['pct_mismatch']:.1f}%", "có cảnh báo không nhất quán", "⚠️")

    a, b = st.columns([1, 1.5])
    with a:
        section("Phân bố cảm xúc theo nội dung")
        fig = go.Figure(go.Pie(labels=sent.label, values=sent.n, hole=.62, marker=dict(colors=[SENT_COLORS[x] for x in sent.label]),
                               textinfo="percent", sort=False))
        fig.update_layout(annotations=[dict(text=f"<b>{sent.n.sum():,}</b><br>review", showarrow=False, font_size=14)], showlegend=True)
        chart(fig, 360)
    with b:
        section("Khía cạnh khách hàng nhắc tới")
        d = asp.sort_values("mentions")
        fig = go.Figure()
        fig.add_bar(y=d.label, x=d.pos, name="Khen", orientation="h", marker_color=MINT)
        fig.add_bar(y=d.label, x=d.neg, name="Chê", orientation="h", marker_color=RED)
        fig.update_layout(barmode="stack", xaxis_title="Số review")
        chart(fig, 360)

    a, b = st.columns(2)
    with a:
        section("Tỷ lệ chê trong số review nhắc tới khía cạnh")
        d = asp.sort_values("neg_rate")
        fig = px.bar(d, x="neg_rate", y="label", orientation="h", text=d.neg_rate.round(1).astype(str) + "%",
                     color="neg_rate", color_continuous_scale=["#CDEFE0", "#F2B8B1", RED])
        fig.update_layout(coloraxis_showscale=False, xaxis_title="% review chê", yaxis_title="")
        chart(fig, 360)
    with b:
        section("Số review chê theo tháng")
        mon = read_data("aspect_monthly.csv")
        if mon is not None:
            mon = mon[mon.month >= "2017-01"]
            names = dict(zip(asp.aspect, asp.label))
            top = asp.sort_values("neg", ascending=False).aspect.head(4).tolist()
            fig = go.Figure()
            for k, a_ in enumerate(top):
                fig.add_scatter(x=mon.month, y=mon[a_], name=names[a_], mode="lines+markers", line=dict(width=2.5))
            fig.update_layout(yaxis_title="Số review chê", xaxis_title="")
            chart(fig, 360)
    st.caption("Cảm xúc và khía cạnh do mô hình dự đoán từ nội dung (huấn luyện trên 600 review gán nhãn tay), không lấy từ số sao. "
               "Các con số là ước lượng, có sai số theo kết quả đánh giá ở trang Review Prediction.")
