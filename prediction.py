from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import review_nlp as rn
from components.ui import SENT_COLORS, badge, chart, chip, hero, kpi, note, section
from utils.model import STAR_LABELS, analyze_one, analyze_table, load_models
from utils.translate import LANG_NAMES, detect_language, to_portuguese

LANG_OPTS = {"Tự nhận diện": "auto", "Tiếng Bồ Đào Nha": "pt", "Tiếng Việt": "vi", "Tiếng Anh": "en"}
EXAMPLES = {"Chọn ví dụ...": "",
            "Nhiều khía cạnh (PT)": "O produto é ótimo, mas a entrega demorou muito e a embalagem chegou danificada.",
            "Giao thiếu hàng (PT)": "Comprei dois e só veio um. Ninguém responde, quero meu dinheiro de volta.",
            "Tiếng Việt": "Sản phẩm rất đẹp nhưng giao hàng chậm quá, hộp bị móp.",
            "Tiếng Anh": "Great quality product, but the seller never answered my messages."}


def prepare_text(text, lang_choice):
    """Nhận diện ngôn ngữ, dịch sang tiếng Bồ Đào Nha nếu cần. Trả về (văn bản đưa vào mô hình, ngôn ngữ, bản dịch, lỗi)."""
    lang = detect_language(text) if lang_choice == "auto" else lang_choice
    if lang == "pt":
        return text, lang, None, None
    tr, err = to_portuguese(text, source=lang)
    return (tr if tr else None), lang, tr, err


def show_result(text, res, lang, translated):
    section("Kết quả phân tích")
    a, b = st.columns([1.3, 1])
    with a:
        st.markdown(f"**Nội dung gốc** ({LANG_NAMES.get(lang, lang)}):")
        st.markdown(f'<div class="quote">{escape(text)}</div>', unsafe_allow_html=True)
        if translated:
            st.markdown("**Bản dịch tiếng Bồ Đào Nha (dịch máy) đưa vào mô hình:**")
            st.markdown(f'<div class="quote">{escape(translated)}</div>', unsafe_allow_html=True)
            note("⚠️ Kết quả được phân tích <b>thông qua dịch máy</b>. Mô hình học trên review tiếng Bồ Đào Nha; độ chính xác với "
                 "review dịch từ tiếng Việt/Anh <b>chưa được kiểm chứng</b> và có thể thấp hơn.", "warn")
        if res["stars"] is not None:
            st.markdown(f"**Số sao người dùng cung cấp:** {'★' * int(res['stars'])}{'☆' * (5 - int(res['stars']))}")
    with b:
        st.markdown("**Cảm xúc tổng thể theo nội dung**")
        st.markdown(badge(res["sentiment"], res["sentiment_vi"]), unsafe_allow_html=True)
        pr = res["sentiment_proba"]
        labels = [rn.SENT_LABELS[k] for k in ["POS", "NEU", "MIX", "NEG"] if k in pr]
        vals = [pr[k] for k in ["POS", "NEU", "MIX", "NEG"] if k in pr]
        fig = go.Figure(go.Bar(x=vals, y=labels, orientation="h", marker_color=[SENT_COLORS[l] for l in labels],
                               text=[f"{v:.0%}" for v in vals], textposition="outside"))
        fig.update_layout(xaxis=dict(range=[0, 1.1], tickformat=".0%"), title="Xác suất của mô hình cảm xúc", margin=dict(t=40))
        chart(fig, 220)
    if res["warning"]:
        note(f"⚠️ <b>Cảnh báo không nhất quán:</b> {res['warning']}.", "warn")
    section("Khía cạnh được nhắc tới và cảm xúc từng khía cạnh")
    if res["aspects"]:
        st.markdown("".join(chip(v["polarity"], rn.ASPECTS[a], res["aspect_proba"][a]) for a, v in res["aspects"].items()),
                    unsafe_allow_html=True)
        rows = [{"Khía cạnh": rn.ASPECTS[a], "Cảm xúc": "Tích cực" if v["polarity"] == "POS" else "Tiêu cực",
                 "Độ tin cậy phát hiện": f"{res['aspect_proba'][a]:.0%}", "Câu liên quan": " | ".join(v["clauses"])} for a, v in res["aspects"].items()]
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
    else:
        st.info("Không phát hiện khía cạnh cụ thể (review quá ngắn hoặc chỉ là nhận xét chung).")
    with st.expander("Dự đoán nhóm số sao (mô hình Câu 3) và cách đọc kết quả"):
        st.write(f"Nhóm số sao dự đoán từ văn bản: **{STAR_LABELS[res['star_group']]}** "
                 f"(xác suất {max(res['star_proba']):.0%}). Đây là mô hình khác, học từ 32 nghìn review gán theo số sao.")
        st.write("Độ tin cậy là xác suất của mô hình Logistic Regression, chỉ mang tính tham khảo. "
                 "Cảm xúc khía cạnh xác định bằng cách tách review thành mệnh đề (theo dấu câu và từ 'mas', 'porém'…) rồi chấm cảm xúc từng mệnh đề.")


def render():
    hero("Phân tích một review mới", "Nhập review bằng tiếng Bồ Đào Nha, tiếng Việt hoặc tiếng Anh. Hệ thống trả về cảm xúc theo nội dung, "
         "các khía cạnh được nhắc tới, cảm xúc từng khía cạnh và cảnh báo nếu số sao trái ngược nội dung.", pill="Review Prediction")
    _, _, cfg, _ = load_models()
    tab1, tab2, tab3 = st.tabs(["✍️ Một review", "📄 Tải file CSV", "📊 Độ chính xác mô hình"])
    with tab1:
        ex = st.selectbox("Ví dụ có sẵn", list(EXAMPLES))
        text = st.text_area("Nội dung review", value=EXAMPLES[ex], height=120, placeholder="Ví dụ: O produto chegou rápido, mas veio com defeito.")
        c1, c2, c3 = st.columns([1, 1, 1])
        lang_choice = LANG_OPTS[c1.selectbox("Ngôn ngữ", list(LANG_OPTS))]
        star_opt = c2.selectbox("Số sao (không bắt buộc)", ["Không cung cấp", 1, 2, 3, 4, 5])
        c3.write(""); c3.write("")
        go_btn = c3.button("Phân tích review", use_container_width=True)
        if go_btn:
            if len(text.strip()) < 3:
                st.warning("Hãy nhập nội dung review.")
            else:
                with st.spinner("Đang phân tích..."):
                    model_text, lang, translated, err = prepare_text(text.strip(), lang_choice)
                if model_text is None:
                    st.error(err + " Chọn 'Tiếng Bồ Đào Nha' nếu bạn nhập review tiếng Bồ Đào Nha.")
                else:
                    stars = None if star_opt == "Không cung cấp" else int(star_opt)
                    res = analyze_one(model_text, stars)
                    show_result(text.strip(), res, lang, translated)
    with tab2:
        st.write("File CSV cần một cột chứa nội dung review; cột số sao (1–5) là tùy chọn. Tối đa 5.000 dòng.")
        up = st.file_uploader("Chọn file CSV", type=["csv"])
        if up is not None:
            try:
                df = pd.read_csv(up, encoding="utf-8-sig")
            except UnicodeDecodeError:
                up.seek(0); df = pd.read_csv(up, encoding="latin-1")
            df = df.head(5000)
            cols = list(df.columns)
            guess = next((c for c in cols if "comment" in c.lower() or "review" in c.lower() or "text" in c.lower()), cols[0])
            c1, c2, c3 = st.columns(3)
            tcol = c1.selectbox("Cột nội dung", cols, index=cols.index(guess))
            scol = c2.selectbox("Cột số sao", ["(không có)"] + cols, index=(["(không có)"] + cols).index("review_score") if "review_score" in cols else 0)
            do_tr = c3.checkbox("Dịch review tiếng Việt/Anh (tối đa 200 dòng)", value=False)
            if st.button("Phân tích file"):
                texts = df[tcol].fillna("").astype(str).tolist()
                translated = [""] * len(texts)
                if do_tr:
                    prog = st.progress(0.0, "Đang dịch...")
                    n_tr = 0
                    for i, t in enumerate(texts):
                        if n_tr < 200 and t.strip() and detect_language(t) != "pt":
                            tr, err = to_portuguese(t)
                            if tr:
                                texts[i], translated[i] = tr, tr
                            n_tr += 1
                        prog.progress((i + 1) / len(texts))
                    prog.empty()
                stars = None if scol == "(không có)" else pd.to_numeric(df[scol], errors="coerce").tolist()
                with st.spinner(f"Đang phân tích {len(texts):,} review..."):
                    out = analyze_table(texts, stars)
                out.insert(1, "ban_dich_pt", translated)
                out["review"] = df[tcol].fillna("").astype(str).values
                st.success(f"Đã phân tích {len(out):,} review. Có cảnh báo trái ngược: {(out.canh_bao != '').sum():,}.")
                a, b = st.columns(2)
                vc = out.cam_xuc.value_counts()
                fig = go.Figure(go.Pie(labels=vc.index, values=vc.values, hole=.6, marker=dict(colors=[SENT_COLORS.get(x, "#ccc") for x in vc.index])))
                fig.update_layout(title="Cảm xúc theo nội dung")
                with a: chart(fig, 300)
                asp_counts = out.khia_canh.str.split("; ").explode().replace("", pd.NA).dropna().value_counts().head(12)
                fig = go.Figure(go.Bar(x=asp_counts.values, y=asp_counts.index, orientation="h", marker_color="#3EB489"))
                fig.update_layout(title="Khía cạnh (+ khen, − chê)", yaxis=dict(autorange="reversed"))
                with b: chart(fig, 300)
                st.dataframe(out, hide_index=True, use_container_width=True)
                st.download_button("⬇️ Tải kết quả CSV", out.to_csv(index=False).encode("utf-8-sig"), "ket_qua_phan_tich_review.csv", "text/csv")
    with tab3:
        m = cfg.get("test_metrics", {})
        c = st.columns(4)
        kpi(c[0], "Cảm xúc tổng thể – Macro-F1", f"{m.get('sentiment_macro_f1', 0):.3f}", f"Accuracy {m.get('sentiment_accuracy', 0):.3f}", "🎯")
        kpi(c[1], "Khía cạnh – Micro-F1", f"{m.get('aspect_micro_f1', 0):.3f}", f"Macro-F1 {m.get('aspect_macro_f1', 0):.3f}", "🧩")
        kpi(c[2], "Cảm xúc từng khía cạnh", f"{m.get('absa_accuracy', 0):.1%}", "accuracy khi biết đúng khía cạnh", "⚖️")
        kpi(c[3], "Dữ liệu gán nhãn", f"{cfg.get('n_labeled', 0)}", "review, test trên 150 review", "🏷️")
        st.write("")
        note(f"Nguồn nhãn: {cfg.get('label_source', '')}. Kết quả đo trên 150 review test chưa dùng khi huấn luyện; "
             "mô hình cuối được huấn luyện lại trên cả 600 review. Lớp Trung tính rất ít mẫu nên kết quả lớp này chưa đáng tin.")
