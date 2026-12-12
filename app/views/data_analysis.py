import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from components.ui import AMBER, MINT, MINT_DARK, RED, chart, hero, kpi, section
from utils.model import read_data


def render():
    hero("Phân tích dữ liệu kinh doanh", "Các phân tích từ Câu 1 có liên quan trực tiếp tới trải nghiệm khách hàng: đơn hàng theo thời gian, "
         "giao hàng trễ và điểm đánh giá, danh mục và khu vực.", pill="Data Analysis")
    k = read_data("dashboard_kpi.csv")
    if k is not None:
        icons = ["🧾", "👥", "🏪", "📦", "🛒", "💰", "🚚", "⏱️", "⭐", "💬"]
        rows = k.head(10).reset_index(drop=True)
        cols = st.columns(5) + (st.columns(5) if len(rows) > 5 else [])
        for i, r in rows.iterrows():
            v = float(r["Giá trị"])
            kpi(cols[i], r["KPI"], f"{v:,.0f}" if v > 1000 else f"{v:,.2f}", str(r["Đơn vị"]), icons[i])
    a, b = st.columns(2)
    with a:
        section("Đơn hàng và doanh thu theo tháng")
        mon = read_data("dashboard_monthly.csv")
        if mon is not None:
            fig = go.Figure()
            fig.add_bar(x=mon["Tháng"], y=mon["GMV (BRL)"], name="GMV (BRL)", marker_color="#CDEFE0", yaxis="y")
            fig.add_scatter(x=mon["Tháng"], y=mon["Số đơn"], name="Số đơn", line=dict(color=MINT_DARK, width=3), yaxis="y2")
            fig.update_layout(yaxis=dict(title="GMV (BRL)"), yaxis2=dict(title="Số đơn", overlaying="y", side="right", showgrid=False))
            chart(fig, 380)
    with b:
        section("Giao trễ và điểm đánh giá")
        ds = read_data("dashboard_delivery_score.csv")
        if ds is not None:
            dsl = ds.melt(id_vars="Mức trễ", value_vars=["% điểm 1-2", "% điểm 3", "% điểm 4-5"], var_name="Nhóm điểm", value_name="% review")
            fig = px.bar(dsl, x="Mức trễ", y="% review", color="Nhóm điểm", barmode="stack",
                         color_discrete_map={"% điểm 1-2": RED, "% điểm 3": AMBER, "% điểm 4-5": MINT})
            chart(fig, 380)
    section("Đơn trễ hạn bị chê những gì?")
    la = read_data("aspect_by_delivery.csv")
    if la is not None:
        m = la.melt(id_vars="aspect", var_name="Giao hàng", value_name="% review chê")
        fig = px.bar(m, x="aspect", y="% review chê", color="Giao hàng", barmode="group", color_discrete_map={"Đúng hạn": MINT, "Trễ hạn": RED})
        fig.update_layout(xaxis_title="")
        chart(fig, 360)
        st.caption("So sánh tỷ lệ review chê từng khía cạnh giữa đơn giao đúng hạn và đơn trễ hạn (tương quan, không phải quan hệ nhân quả).")
    a, b = st.columns(2)
    with a:
        section("Top danh mục theo doanh thu")
        cat = read_data("dashboard_category.csv")
        if cat is not None:
            fig = px.bar(cat.head(10).iloc[::-1], x="gmv", y="category", orientation="h", color_discrete_sequence=[MINT])
            fig.update_layout(xaxis_title="GMV (BRL)", yaxis_title="")
            chart(fig, 400)
    with b:
        section("Bang có nhiều đơn và tỷ lệ giao trễ")
        stt = read_data("dashboard_state.csv")
        if stt is not None:
            fig = px.bar(stt.head(12).iloc[::-1], x="so_don", y="customer_state", orientation="h", color="ti_le_tre",
                         color_continuous_scale=["#CDEFE0", "#F2B8B1", RED], labels={"so_don": "Số đơn", "customer_state": "", "ti_le_tre": "% trễ"})
            chart(fig, 400)
