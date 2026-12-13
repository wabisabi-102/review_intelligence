"""Trang 1 - Tổng quan: quy mô dữ liệu, điểm sao, cảm xúc theo nội dung và các phát hiện chính."""
import plotly.graph_objects as go
import streamlit as st

from components.ui import (MIX, MUTED, NEG, PRIMARY, SENT_COLORS, SENT_ORDER, chart, insight, kpi, page_header, section)
from utils.model import read_data

STAR_GROUP_COLOR = {1: NEG, 2: NEG, 3: MIX, 4: PRIMARY, 5: PRIMARY}


def render():
    page_header("Tổng quan", "Khách hàng đang nói gì về trải nghiệm mua sắm?",
                "Bức tranh chung về phản hồi khách hàng: điểm đánh giá, cảm xúc trong nội dung review "
                "và những vấn đề được phản ánh nhiều nhất.",
                scope="Dữ liệu lịch sử Olist Brazilian E-Commerce, 2016–2018 · review tiếng Bồ Đào Nha")
    ov, sent = read_data("overview.json"), read_data("sentiment_dist.csv")
    asp, scores = read_data("aspect_stats.csv"), read_data("dashboard_review_score.csv")
    if ov is None or sent is None or asp is None:
        st.error("Thiếu dữ liệu tổng hợp trong app/data.")
        return

    c = st.columns(4)
    kpi(c[0], "Tổng số review", f"{ov['n_reviews_total']:,}", "toàn bộ đánh giá trong dữ liệu")
    kpi(c[1], "Review có nội dung", f"{ov['n_reviews_text']:,}",
        f"{ov['n_reviews_text'] / ov['n_reviews_total']:.1%} tổng số review", "#5B8FC7")
    kpi(c[2], "Điểm sao trung bình", f"{ov['avg_star']:.2f} / 5", "mức độ hài lòng theo điểm sao", MIX)
    kpi(c[3], "Nội dung tiêu cực", f"{ov['pct_negative_text']:.1f}%", "trong review có nội dung", NEG)

    a, b = st.columns(2, gap="medium")
    with a:
        section("Phân bố điểm sao", "Mức độ hài lòng khách hàng tự chấm (1–5 sao)")
        if scores is not None:
            s = scores.sort_values("review_score")
            pct = s.so_review / s.so_review.sum() * 100
            fig = go.Figure(go.Bar(x=[f"{int(v)} ★" for v in s.review_score], y=s.so_review,
                                   marker_color=[STAR_GROUP_COLOR[int(v)] for v in s.review_score],
                                   text=[f"{p:.1f}%" for p in pct], textposition="outside", cliponaxis=False,
                                   hovertemplate="%{x}: %{y:,} review<extra></extra>"))
            fig.update_layout(yaxis=dict(title="Số review", tickformat=","), margin=dict(t=28))
            chart(fig, 330)
    with b:
        section("Cảm xúc trong nội dung review", "Do mô hình phân tích từ văn bản, không dựa vào điểm sao")
        s = sent.set_index("label").reindex(SENT_ORDER).dropna(subset=["n"])
        fig = go.Figure(go.Pie(labels=s.index, values=s.n, hole=.64, sort=False, direction="clockwise",
                               marker=dict(colors=[SENT_COLORS[x] for x in s.index], line=dict(color="#fff", width=2)),
                               textinfo="percent", textfont=dict(size=12),
                               hovertemplate="%{label}: %{value:,} review (%{percent})<extra></extra>"))
        fig.update_layout(annotations=[dict(text=f"<b>{int(s.n.sum()):,}</b><br><span style='font-size:12px;color:{MUTED}'>review có nội dung</span>",
                                            showarrow=False, font_size=17)],
                          legend=dict(orientation="h", y=-0.08, x=0.5, xanchor="center"), margin=dict(t=24, l=16, r=16, b=24))
        chart(fig, 330)

    section("Phát hiện nổi bật")
    top = asp.sort_values("pct_reviews", ascending=False).iloc[0]
    dl = read_data("aspect_by_delivery.csv")
    c = st.columns(3, gap="medium")
    insight(c[0], f"{top.pct_reviews:.0f}%", f"Review đề cập “{top.label}”",
            f"Khía cạnh được nhắc tới nhiều nhất; {top.neg_rate:.0f}% trong số đó mang cảm xúc tiêu cực.")
    if dl is not None and (dl.aspect == "Giao hàng & thời gian").any():
        r = dl[dl.aspect == "Giao hàng & thời gian"].iloc[0]
        insight(c[1], f"{r['Trễ hạn']:.0f}%", "Đơn giao trễ có phản hồi tiêu cực về giao hàng",
                f"So với {r['Đúng hạn']:.0f}% ở đơn giao đúng hạn. Với đơn trễ, đây là vấn đề bị phản ánh nhiều nhất.")
    insight(c[2], f"{ov['pct_mismatch']:.1f}%", "Điểm sao không khớp nội dung",
            "Ví dụ cho 4–5 sao nhưng nội dung tiêu cực. Hệ thống tự gắn cảnh báo cho các review này.")

    ds = read_data("dashboard_delivery_score.csv")
    if ds is not None:
        section("Thời gian giao hàng và mức độ hài lòng", "Tỷ lệ điểm sao theo số ngày giao sớm hoặc trễ so với ngày hẹn")
        fig = go.Figure()
        for col, name, color in [("% điểm 4-5", "4–5 sao", PRIMARY), ("% điểm 3", "3 sao", MIX), ("% điểm 1-2", "1–2 sao", NEG)]:
            fig.add_bar(x=ds["Mức trễ"], y=ds[col], name=name, marker_color=color,
                        hovertemplate="%{x}: %{y:.1f}%<extra>" + name + "</extra>")
        fig.update_layout(barmode="stack", yaxis=dict(title="% review", ticksuffix="%", range=[0, 100]), margin=dict(t=20))
        chart(fig, 360)
