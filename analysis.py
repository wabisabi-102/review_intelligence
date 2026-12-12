import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from components.ui import MINT, MINT_DEEP, RED, chart, hero, quote, section
from utils.model import read_data

ACTIONS = {
    "SHIP": "Theo dõi đơn sắp trễ hạn, chủ động báo khách và đổi đơn vị vận chuyển ở tuyến hay trễ; cập nhật trạng thái 'đã giao' chính xác.",
    "MISS": "Kiểm tra số lượng khi đóng gói đơn nhiều món; báo rõ khi đơn được tách thành nhiều kiện giao khác ngày.",
    "DESC": "Rà soát ảnh và mô tả sản phẩm (màu, kích thước, model); xử lý người bán có tỷ lệ giao sai cao.",
    "PROD": "Đánh giá lại nhà cung cấp/danh mục có tỷ lệ chê chất lượng cao; thêm kiểm tra chất lượng trước khi giao.",
    "SELL": "Đặt thời hạn phản hồi khách cho người bán; theo dõi người bán không trả lời tin nhắn.",
    "REFUND": "Rút ngắn quy trình đổi trả/hoàn tiền, có hướng dẫn rõ ràng ngay trên đơn hàng.",
    "PACK": "Chuẩn hóa vật liệu đóng gói cho hàng dễ vỡ; yêu cầu hộp đúng kích thước.",
}


def render():
    hero("Phân tích review khách hàng", "Khách hàng phàn nàn về điều gì nhiều nhất, khía cạnh nào được khen, từ khóa nổi bật, "
         "review đại diện và vấn đề theo danh mục sản phẩm.", pill="Customer Review Analysis")
    asp = read_data("aspect_stats.csv")
    if asp is None:
        st.error("Thiếu dữ liệu app/data/aspect_stats.csv."); return
    names = dict(zip(asp.aspect, asp.label))

    section("Vấn đề nên ưu tiên cải thiện")
    pr = asp.copy()
    pr["impact"] = pr.neg * (5 - pr.avg_star_when_neg.fillna(3))
    pr = pr.sort_values("impact", ascending=False).head(4)
    cols = st.columns(len(pr))
    for k, (col, (_, r)) in enumerate(zip(cols, pr.iterrows())):
        col.markdown(f'<div class="card"><div class="prio"><div class="prio-rank">{k + 1}</div><div><b>{r.label}</b><br>'
                     f'<span class="mt-note">{int(r.neg):,} review chê · sao TB khi chê {r.avg_star_when_neg:.2f}</span></div></div>'
                     f'<p style="margin:.6rem 0 0;font-size:.88rem">{ACTIONS.get(r.aspect, "")}</p></div>', unsafe_allow_html=True)
    st.caption("Mức ưu tiên = số review chê × (5 − số sao trung bình của các review chê đó): vấn đề vừa phổ biến vừa làm khách chấm điểm thấp xếp trước.")

    a, b = st.columns(2)
    with a:
        section("Tần suất các khía cạnh (% review)")
        d = asp.sort_values("pct_reviews")
        fig = px.bar(d, x="pct_reviews", y="label", orientation="h", text=d.pct_reviews.round(1).astype(str) + "%", color_discrete_sequence=[MINT])
        fig.update_layout(xaxis_title="% review nhắc tới", yaxis_title="")
        chart(fig, 340)
    with b:
        section("Tỷ lệ khen / chê theo khía cạnh")
        d = asp.assign(pos_pct=asp.pos / asp.mentions * 100, neg_pct=asp.neg / asp.mentions * 100).sort_values("neg_pct")
        fig = go.Figure()
        fig.add_bar(y=d.label, x=-d.neg_pct, name="Chê", orientation="h", marker_color=RED, text=d.neg_pct.round(0).astype(int).astype(str) + "%")
        fig.add_bar(y=d.label, x=d.pos_pct, name="Khen", orientation="h", marker_color=MINT, text=d.pos_pct.round(0).astype(int).astype(str) + "%")
        fig.update_layout(barmode="relative", xaxis=dict(title="% trong số review nhắc tới khía cạnh", tickvals=[-100, -50, 0, 50, 100],
                                                         ticktext=["100", "50", "0", "50", "100"]))
        chart(fig, 340)

    section("Từ khóa nổi bật và review đại diện")
    c1, c2 = st.columns([1, 1])
    sel = c1.selectbox("Khía cạnh", list(names), format_func=lambda a: names[a])
    pol = c2.radio("Loại review", ["Chê", "Khen"], horizontal=True)
    a, b = st.columns([1, 1.3])
    kw = read_data("aspect_keywords.csv")
    with a:
        if kw is not None and (kw.aspect == sel).any():
            d = kw[kw.aspect == sel].head(12).iloc[::-1]
            fig = px.bar(d, x="score", y="term", orientation="h", color_discrete_sequence=[MINT_DEEP])
            fig.update_layout(title=f"Từ đặc trưng của review chê '{names[sel]}'", xaxis_title="Mức đặc trưng (TF-IDF)", yaxis_title="")
            chart(fig, 380)
        else:
            st.info("Chưa đủ review chê để trích từ khóa cho khía cạnh này.")
    with b:
        reps = read_data("representative_reviews.csv")
        if reps is not None:
            d = reps[(reps.aspect == sel) & (reps.polarity == ("NEG" if pol == "Chê" else "POS"))].head(5)
            if d.empty:
                st.info("Không có review mẫu.")
            for _, r in d.iterrows():
                quote(r.review_comment_message, f"{int(r.review_score)}★ · danh mục: {r.category}")

    section("Vấn đề theo danh mục sản phẩm")
    ca = read_data("aspect_by_category.csv")
    if ca is not None:
        heat = ca.pivot(index="category", columns="label", values="neg_rate")[[names[a] for a in names]]
        fig = px.imshow(heat.round(1), text_auto=True, aspect="auto", color_continuous_scale=["#FFFFFF", "#CDEFE0", "#3EB489", "#145A44"],
                        labels=dict(color="% review chê"))
        fig.update_layout(xaxis_title="", yaxis_title="", title="% review chê từng khía cạnh – 12 danh mục nhiều review nhất")
        chart(fig, 470)
    mm = read_data("mismatch_examples.csv")
    if mm is not None:
        section("Review có số sao trái ngược nội dung")
        mm = mm.assign(sentiment=mm.sentiment.map({"POS": "Tích cực", "NEG": "Tiêu cực", "MIX": "Trái chiều", "NEU": "Trung tính"}))
        st.dataframe(mm.rename(columns={"review_score": "Số sao", "sentiment": "Cảm xúc nội dung", "warning": "Cảnh báo", "category": "Danh mục",
                                        "review_comment_message": "Review"}).head(50), hide_index=True, use_container_width=True, height=300)
