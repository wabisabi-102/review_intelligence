"""Trang 2 - Phân tích phản hồi: khía cạnh được đề cập, cảm xúc theo khía cạnh, vấn đề được phản ánh, xu hướng và danh mục."""
from html import escape

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from components.ui import (ACCENT, NEG, PRIMARY, PRIMARY_LIGHT, box, chart, page_header, section)
from utils.model import read_data

# Nghĩa tham khảo (dịch tay) cho các từ khóa tiếng Bồ Đào Nha hiển thị trên trang
GLOSS = {
    "ainda": "vẫn", "ainda nao": "vẫn chưa", "nao recebi": "chưa nhận được", "recebi": "đã nhận", "entregue": "đã giao",
    "nao entregue": "chưa giao", "nao chegou": "chưa đến", "entrega": "giao hàng", "recebi produto": "đã nhận sản phẩm",
    "correios": "bưu điện", "produto nao": "sản phẩm không", "dia": "ngày", "frete": "phí vận chuyển", "demorou": "mất nhiều thời gian",
    "demora": "chậm trễ", "defeito": "lỗi", "qualidade": "chất lượng", "nao gostei": "không thích", "produto": "sản phẩm",
    "ruim": "tệ", "achei": "tôi thấy", "veio defeito": "nhận về bị lỗi", "material": "chất liệu", "veio": "nhận được",
    "funciona": "hoạt động", "gostei": "thích", "nao funciona": "không hoạt động", "pessima": "rất tệ", "pessimo": "rất tệ",
    "pessima qualidade": "chất lượng rất tệ", "embalagem": "bao bì", "caixa": "hộp", "quebrado": "bị vỡ", "amassada": "bị móp",
    "amassado": "bị móp", "embalado": "được đóng gói", "porem": "tuy nhiên", "danificado": "bị hư hại", "veio quebrado": "nhận về bị vỡ",
    "sem": "không có", "mal": "kém", "avariado": "bị hỏng", "caixas": "các hộp", "foto": "ảnh", "diferente": "khác",
    "errado": "sai", "errada": "sai", "original": "chính hãng", "cor": "màu", "modelo": "mẫu", "descricao": "mô tả",
    "anuncio": "tin đăng bán", "outro": "cái khác", "produto veio": "sản phẩm nhận được", "pedi": "đã đặt", "comprei": "đã mua",
    "veio errado": "giao sai", "troca": "đổi hàng", "devolucao": "trả hàng", "quero": "tôi muốn", "dinheiro": "tiền",
    "devolver": "trả lại", "trocar": "đổi", "cancelamento": "hủy đơn", "volta": "trả lại", "dinheiro volta": "hoàn tiền",
    "solicitei": "đã yêu cầu", "compra": "đơn mua", "pedido": "đơn hàng", "cancelar": "hủy", "valor": "số tiền", "apenas": "chỉ",
    "dois": "hai", "duas": "hai", "faltando": "còn thiếu", "falta": "thiếu", "faltou": "bị thiếu", "produtos": "các sản phẩm",
    "somente": "chỉ", "nao veio": "không được giao", "recebi apenas": "chỉ nhận được", "unidades": "chiếc", "comprei dois": "mua hai cái",
    "loja": "cửa hàng", "lojas": "cửa hàng", "lannister": "tên một cửa hàng", "contato": "liên hệ", "resposta": "trả lời",
    "empresa": "công ty", "retorno": "hồi âm", "nem": "thậm chí không", "agora": "bây giờ", "problema": "vấn đề",
    "vendedor": "người bán", "cliente": "khách hàng", "site": "trang web",
}

TREND_COLORS = [NEG, PRIMARY, "#E3A35B", "#8FB9DF"]


def render():
    page_header("Phân tích phản hồi", "Khách hàng phản ánh điều gì, về khía cạnh nào?",
                "Mô hình tự nhận diện 7 khía cạnh trong nội dung review và xác định cảm xúc tích cực hay tiêu cực cho từng khía cạnh.")
    asp = read_data("aspect_stats.csv")
    if asp is None:
        st.error("Thiếu dữ liệu app/data/aspect_stats.csv.")
        return
    names = dict(zip(asp.aspect, asp.label))
    order = asp.sort_values("pct_reviews")                       # thứ tự chung cho 2 biểu đồ đầu

    section("Khía cạnh được đề cập và cảm xúc", "Tính trên các review có nội dung; một review có thể đề cập nhiều khía cạnh")
    a, b = st.columns(2, gap="medium")
    with a:
        fig = go.Figure(go.Bar(x=order.pct_reviews, y=order.label, orientation="h", marker_color=PRIMARY,
                               text=[f"{v:.1f}%" for v in order.pct_reviews], textposition="outside", cliponaxis=False,
                               customdata=order.mentions, hovertemplate="%{y}: %{customdata:,} review (%{x:.1f}%)<extra></extra>"))
        fig.update_layout(title="Mức độ được đề cập (% review)", xaxis=dict(ticksuffix="%", showgrid=False, showticklabels=False),
                          yaxis_title="", margin=dict(r=40))
        chart(fig, 360)
    with b:
        pos = order.pos / order.mentions * 100
        neg = order.neg / order.mentions * 100
        fig = go.Figure()
        fig.add_bar(x=pos, y=order.label, orientation="h", name="Tích cực", marker_color=PRIMARY,
                    text=[f"{v:.0f}%" for v in pos], textposition="inside", insidetextanchor="middle",
                    hovertemplate="%{y}<br>Tích cực: %{x:.1f}%<extra></extra>")
        fig.add_bar(x=neg, y=order.label, orientation="h", name="Tiêu cực", marker_color=NEG,
                    text=[f"{v:.0f}%" for v in neg], textposition="inside", insidetextanchor="middle",
                    hovertemplate="%{y}<br>Tiêu cực: %{x:.1f}%<extra></extra>")
        fig.update_layout(title="Tỷ lệ tích cực / tiêu cực theo khía cạnh", barmode="stack",
                          xaxis=dict(range=[0, 100], ticksuffix="%"), yaxis=dict(showticklabels=False), uniformtext=dict(minsize=10, mode="hide"))
        chart(fig, 360)

    section("Vấn đề được phản ánh nhiều nhất", "Xếp theo số review có cảm xúc tiêu cực về khía cạnh đó")
    a, b = st.columns([1, 1.45], gap="medium")
    with a:
        top = asp.sort_values("neg", ascending=False).head(5)
        rows = "".join(
            f'<div class="rank-item"><div class="rank-no">{i + 1}</div><div><div class="rank-name">{escape(r.label)}</div>'
            f'<div class="rank-meta">{r.neg_rate:.0f}% phản hồi về khía cạnh này là tiêu cực</div></div>'
            f'<div class="rank-val">{int(r.neg):,}<small>review tiêu cực</small></div></div>'
            for i, (_, r) in enumerate(top.iterrows()))
        st.markdown(f'<div class="card">{rows}</div>', unsafe_allow_html=True)
    with b:
        mon = read_data("aspect_monthly.csv")
        if mon is not None:
            mon = mon[mon.month >= "2017-01"]
            fig = go.Figure()
            for k, code in enumerate(top.aspect.head(4)):
                fig.add_scatter(x=mon.month, y=mon[code], name=names[code], mode="lines", line=dict(width=2.4, color=TREND_COLORS[k]),
                                hovertemplate="%{x}: %{y:,} review<extra>" + names[code] + "</extra>")
            fig.update_layout(title="Số review tiêu cực theo tháng", yaxis_title="", hovermode="x unified", legend=dict(y=-0.22))
            chart(fig, 340)

    dl = read_data("aspect_by_delivery.csv")
    if dl is not None:
        section("Giao đúng hạn và giao trễ", "Tỷ lệ review có phản hồi tiêu cực về từng khía cạnh, tách theo tình trạng giao hàng")
        d = dl.sort_values("Trễ hạn")
        fig = go.Figure()
        fig.add_bar(y=d.aspect, x=d["Đúng hạn"], name="Đơn giao đúng hạn", orientation="h", marker_color=ACCENT,
                    hovertemplate="%{y}: %{x:.1f}%<extra>Đúng hạn</extra>")
        fig.add_bar(y=d.aspect, x=d["Trễ hạn"], name="Đơn giao trễ", orientation="h", marker_color=NEG,
                    text=[f"{v:.0f}%" for v in d["Trễ hạn"]], textposition="outside", cliponaxis=False,
                    hovertemplate="%{y}: %{x:.1f}%<extra>Trễ hạn</extra>")
        fig.update_layout(barmode="group", xaxis=dict(ticksuffix="%", title="% review tiêu cực"), yaxis_title="", margin=dict(t=20, r=40),
                          bargap=.25, bargroupgap=.08)
        chart(fig, 400)
        st.caption("Thể hiện mối liên hệ giữa giao trễ và phản hồi tiêu cực, không khẳng định quan hệ nhân quả.")

    ca = read_data("aspect_by_category.csv")
    if ca is not None:
        section("Theo danh mục sản phẩm", "% review tiêu cực về từng khía cạnh, 12 danh mục có nhiều review nhất")
        heat = ca.pivot(index="category", columns="label", values="neg_rate")[[names[a] for a in names]]
        fig = px.imshow(heat.round(1), text_auto=True, aspect="auto",
                        color_continuous_scale=["#FFFFFF", PRIMARY_LIGHT, ACCENT, PRIMARY, "#1F4E7A"],
                        labels=dict(color="% tiêu cực", x="", y=""))
        fig.update_traces(hovertemplate="%{y} · %{x}: %{z:.1f}%<extra></extra>", textfont=dict(size=11))
        fig.update_layout(xaxis=dict(side="top", tickangle=0, tickfont=dict(size=11)), coloraxis_colorbar=dict(thickness=10, ticksuffix="%"),
                          margin=dict(t=60))
        chart(fig, 500)

    kw = read_data("aspect_keywords.csv")
    if kw is not None:
        section("Từ khóa đặc trưng của phản hồi tiêu cực", "Từ (tiếng Bồ Đào Nha) xuất hiện nổi bật trong review tiêu cực về khía cạnh được chọn")
        a, b = st.columns([1, 2], gap="medium")
        sel = a.selectbox("Khía cạnh", list(names), format_func=lambda x: names[x])
        a.markdown('<p class="muted">Nghĩa tiếng Việt chỉ mang tính tham khảo. Thanh càng dài, từ càng đặc trưng cho nhóm review này.</p>',
                   unsafe_allow_html=True)
        d = kw[kw.aspect == sel].head(10).iloc[::-1]
        with b:
            if d.empty:
                st.info("Chưa đủ review tiêu cực để trích từ khóa cho khía cạnh này.")
            else:
                ylab = [f"{t} · {GLOSS[t]}" if t in GLOSS else t for t in d.term]
                fig = go.Figure(go.Bar(x=d.score, y=ylab, orientation="h", marker_color=PRIMARY,
                                       hovertemplate="%{y}<extra></extra>"))
                fig.update_layout(xaxis=dict(showticklabels=False, showgrid=False, title="Mức độ đặc trưng"), yaxis_title="", margin=dict(t=16))
                chart(fig, 330)

    ov = read_data("overview.json")
    section("Điểm sao không khớp nội dung")
    pct = f"{ov['pct_mismatch']:.1f}%" if ov else "Một phần"
    box(f"<b>{pct}</b> review có nội dung bị gắn cảnh báo vì điểm sao trái ngược với cảm xúc trong văn bản: "
        "cho 4–5 sao nhưng nội dung tiêu cực, hoặc cho 1–2 sao nhưng nội dung tích cực hay trái chiều. "
        "Bạn có thể thử ngay ở trang <b>Phân tích review</b> bằng cách nhập review kèm điểm sao.", "info")
