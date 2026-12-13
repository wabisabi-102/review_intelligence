"""Trang 3 - Phân tích review: thử mô hình trực tiếp với một review hoặc một file CSV."""
from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import review_nlp as rn
from components.ui import (PRIMARY, SENT_COLORS, SENT_ORDER, box, chart, satisfaction_from_stars, section, stars_html)
from utils.model import STAR_LABELS, analyze_one, analyze_table, load_models
from utils.translate import LANG_NAMES, detect_language, to_portuguese

LANG_OPTS = {"Tự nhận diện": "auto", "Tiếng Bồ Đào Nha": "pt", "Tiếng Việt": "vi", "Tiếng Anh": "en"}
SAMPLES = {
    "Nhiều khía cạnh": ("O produto é ótimo, mas a entrega demorou muito e a embalagem chegou danificada.", None),
    "Giao thiếu hàng": ("Comprei dois e só veio um. Ninguém responde, quero meu dinheiro de volta.", 2),
    "5 sao nhưng tiêu cực": ("Produto chegou quebrado e o vendedor não responde. Péssima experiência.", 5),
    "Tiếng Việt": ("Sản phẩm rất đẹp, đúng mô tả nhưng giao hàng chậm quá, hộp bị móp.", None),
}
SENT_HINT = {"POS": "Nội dung thể hiện sự hài lòng", "NEG": "Nội dung thể hiện sự không hài lòng",
             "MIX": "Nội dung có cả ý tích cực và tiêu cực", "NEU": "Nội dung mang tính thông tin, không rõ cảm xúc"}


def _load_sample(name):
    text, stars = SAMPLES[name]
    st.session_state.review_text = text
    st.session_state.review_stars = stars
    st.session_state.pop("review_result", None)


def _clear():
    st.session_state.review_text = ""
    st.session_state.review_stars = None
    st.session_state.pop("review_result", None)


def prepare_text(text, lang_choice):
    """Nhận diện ngôn ngữ, dịch sang tiếng Bồ Đào Nha nếu cần. Trả về (văn bản đưa vào mô hình, ngôn ngữ, bản dịch, lỗi)."""
    lang = detect_language(text) if lang_choice == "auto" else lang_choice
    if lang == "pt":
        return text, lang, None, None
    tr, err = to_portuguese(text, source=lang)
    return (tr if tr else None), lang, tr, err


def warning_text(label, stars):
    """Diễn đạt lại cảnh báo của review_nlp.consistency_warning bằng thuật ngữ tích cực / tiêu cực."""
    if label == "NEG":
        return f"Khách cho {stars} sao nhưng nội dung review tiêu cực."
    if label == "POS":
        return f"Khách cho {stars} sao nhưng nội dung review tích cực."
    return f"Khách cho {stars} sao nhưng nội dung review có cả ý tích cực và tiêu cực."


def prob_bars(proba, label):
    rows = ""
    for code in ["POS", "NEU", "MIX", "NEG"]:
        if code not in proba:
            continue
        name = rn.SENT_LABELS[code]
        w = proba[code] * 100
        strong = " strong" if code == label else ""
        rows += (f'<div class="pbar{strong}"><span class="pbar-name">{name}</span><span class="pbar-track">'
                 f'<span class="pbar-fill" style="width:{w:.1f}%;background:{SENT_COLORS[name]}"></span></span>'
                 f'<span class="pbar-val">{w:.0f}%</span></div>')
    return rows


def show_result(r):
    res, stars = r["res"], r["res"]["stars"]
    label = res["sentiment"]
    proba = res["sentiment_proba"]
    if label == max(proba, key=proba.get):
        how = f"độ tin cậy {proba[label]:.0%}"
    else:   # nhãn cuối được điều chỉnh theo cảm xúc các khía cạnh (review_nlp.combine_overall)
        how = "kết luận từ cảm xúc của các khía cạnh bên dưới"
    st.markdown(f'<div class="card" style="margin-bottom:.8rem"><div class="result-label">Cảm xúc trong nội dung</div>'
                f'<div class="result-big {label}">{escape(res["sentiment_vi"])}</div>'
                f'<div class="result-meta">{SENT_HINT[label]} · {how}</div>'
                f'<div style="margin-top:1rem">{prob_bars(res["sentiment_proba"], label)}</div></div>', unsafe_allow_html=True)

    a, b = st.columns(2, gap="small")
    with a:
        if stars is not None:
            sat = satisfaction_from_stars(stars)
            body = f'{stars_html(stars)}<div class="result-meta"><b>{sat}</b> · theo điểm sao khách chấm</div>'
        else:
            g = res["star_group"]
            body = (f'<div style="font-weight:600">{escape(STAR_LABELS[g])}</div>'
                    f'<div class="result-meta">Ước tính từ nội dung (chưa có điểm sao) · {max(res["star_proba"]):.0%}</div>')
        st.markdown(f'<div class="card"><div class="result-label">Mức độ hài lòng</div>{body}</div>', unsafe_allow_html=True)
    with b:
        if stars is None:
            icon, title, text, kind = "ⓘ", "Chưa kiểm tra", "Chọn điểm sao để so sánh với nội dung.", "info"
        elif res["warning"]:
            icon, title, text, kind = "⚠", "Không nhất quán", warning_text(label, stars), "warn"
        else:
            icon, title, text, kind = "✓", "Nhất quán", "Điểm sao phù hợp với cảm xúc trong nội dung.", "ok"
        st.markdown(f'<div class="card check-card {kind}"><div class="result-label">Điểm sao và nội dung</div>'
                    f'<div style="font-weight:700">{icon} {title}</div><div class="result-meta">{escape(text)}</div></div>',
                    unsafe_allow_html=True)

    asp = res["aspects"]
    section(f"Khía cạnh được đề cập ({len(asp)})")
    if asp:
        cards = ""
        for code, v in asp.items():
            pol = v["polarity"]
            clause = " … ".join(v["clauses"][:2])
            cards += (f'<div class="aspect-card {pol}"><div class="aspect-top"><span class="aspect-name">{escape(rn.ASPECTS[code])}</span>'
                      f'<span class="aspect-pol">{"Tích cực" if pol == "POS" else "Tiêu cực"}</span></div>'
                      f'<div class="aspect-clause">“{escape(clause)}”</div>'
                      f'<div class="aspect-conf">Độ tin cậy nhận diện {res["aspect_proba"][code]:.0%}</div></div>')
        st.markdown(cards, unsafe_allow_html=True)
    else:
        box("Không nhận diện được khía cạnh cụ thể. Review có thể quá ngắn hoặc chỉ là nhận xét chung.", "info")

    if r["translated"]:
        with st.expander(f"Bản dịch đưa vào mô hình ({LANG_NAMES.get(r['lang'], r['lang'])} → tiếng Bồ Đào Nha)"):
            st.markdown(f'<div class="quote">{escape(r["translated"])}</div>', unsafe_allow_html=True)
            st.caption("Mô hình học trên review tiếng Bồ Đào Nha nên review tiếng Việt/Anh được dịch máy trước khi phân tích. "
                       "Kết quả qua dịch máy có thể kém chính xác hơn.")


def single_review():
    st.session_state.setdefault("review_text", "")
    st.session_state.setdefault("review_stars", None)
    left, right = st.columns([1, 1.25], gap="large")
    with left:
        st.markdown('<div class="result-label">Thử nhanh với review mẫu</div>', unsafe_allow_html=True)
        cols = st.columns(2)
        for i, name in enumerate(SAMPLES):
            cols[i % 2].button(name, key=f"sample_{i}", on_click=_load_sample, args=(name,), width="stretch")
        st.text_area("Nội dung review", key="review_text", height=150,
                     placeholder="Nhập review bằng tiếng Bồ Đào Nha, tiếng Việt hoặc tiếng Anh…")
        st.segmented_control("Điểm sao (không bắt buộc)", [1, 2, 3, 4, 5], key="review_stars", format_func=lambda x: f"{x} ★")
        lang_choice = LANG_OPTS[st.selectbox("Ngôn ngữ review", list(LANG_OPTS))]
        b1, b2 = st.columns([2.2, 1])
        run = b1.button("Phân tích review", type="primary", width="stretch")
        b2.button("Xóa", on_click=_clear, width="stretch")
        if run:
            text = st.session_state.review_text.strip()
            if len(text) < 3:
                st.warning("Hãy nhập nội dung review trước khi phân tích.")
            else:
                with st.spinner("Đang phân tích review…"):
                    model_text, lang, translated, err = prepare_text(text, lang_choice)
                    if model_text is None:
                        st.session_state.pop("review_result", None)
                        st.error(f"{err} Hãy chọn ngôn ngữ “Tiếng Bồ Đào Nha” nếu review viết bằng tiếng Bồ Đào Nha.")
                    else:
                        stars = st.session_state.review_stars
                        st.session_state.review_result = {"res": analyze_one(model_text, None if stars is None else int(stars)),
                                                          "lang": lang, "translated": translated}
    with right:
        r = st.session_state.get("review_result")
        if r is None:
            st.markdown('<div class="empty-state"><b>Kết quả phân tích sẽ hiển thị ở đây</b>'
                        'Cảm xúc trong nội dung · mức độ hài lòng · các khía cạnh được đề cập và cảm xúc từng khía cạnh · '
                        'kiểm tra điểm sao có khớp nội dung</div>', unsafe_allow_html=True)
        else:
            show_result(r)


BATCH_COLS = {"review": "Review", "so_sao": "Điểm sao", "cam_xuc": "Cảm xúc", "do_tin_cay": "Độ tin cậy",
              "khia_canh": "Khía cạnh (+ tích cực, − tiêu cực)", "nhom_sao_du_doan": "Mức độ hài lòng ước tính", "canh_bao": "Cảnh báo"}


def batch_reviews():
    st.markdown('<p class="muted">File CSV cần một cột nội dung review; cột điểm sao (1–5) là tùy chọn. Tối đa 5.000 dòng.</p>',
                unsafe_allow_html=True)
    up = st.file_uploader("Chọn file CSV", type=["csv"], label_visibility="collapsed")
    if up is None:
        return
    try:
        df = pd.read_csv(up, encoding="utf-8-sig")
    except UnicodeDecodeError:
        up.seek(0)
        df = pd.read_csv(up, encoding="latin-1")
    df = df.head(5000)
    cols = list(df.columns)
    if not cols:
        st.error("File không có cột dữ liệu.")
        return
    guess = next((c for c in cols if any(k in c.lower() for k in ("comment", "review", "text", "noi_dung"))), cols[0])
    c1, c2, c3 = st.columns(3)
    tcol = c1.selectbox("Cột nội dung", cols, index=cols.index(guess))
    star_opts = ["(không có)"] + cols
    scol = c2.selectbox("Cột điểm sao", star_opts, index=star_opts.index("review_score") if "review_score" in cols else 0)
    c3.write("")
    do_tr = c3.checkbox("Dịch review tiếng Việt/Anh (tối đa 200 dòng)")
    if not st.button("Phân tích file", type="primary"):
        return
    texts = df[tcol].fillna("").astype(str).tolist()
    if do_tr:
        prog = st.progress(0.0, "Đang dịch…")
        n_tr = 0
        for i, t in enumerate(texts):
            if n_tr < 200 and t.strip() and detect_language(t) != "pt":
                tr, _ = to_portuguese(t)
                if tr:
                    texts[i] = tr
                n_tr += 1
            prog.progress((i + 1) / len(texts))
        prog.empty()
    stars = None if scol == "(không có)" else pd.to_numeric(df[scol], errors="coerce").tolist()
    with st.spinner(f"Đang phân tích {len(texts):,} review…"):
        out = analyze_table(texts, stars)
    out["review"] = df[tcol].fillna("").astype(str).values
    out["canh_bao"] = out.canh_bao.str.replace("có cả khen và chê", "có cả ý tích cực và tiêu cực", regex=False)

    vc = out.cam_xuc.value_counts()
    m = st.columns(4)
    m[0].metric("Số review", f"{len(out):,}")
    m[1].metric("Tích cực", f"{vc.get('Tích cực', 0) / len(out):.0%}")
    m[2].metric("Tiêu cực", f"{vc.get('Tiêu cực', 0) / len(out):.0%}")
    m[3].metric("Cảnh báo không nhất quán", f"{(out.canh_bao != '').sum():,}")
    a, b = st.columns(2, gap="medium")
    with a:
        labels = [x for x in SENT_ORDER if x in vc.index]
        fig = go.Figure(go.Pie(labels=labels, values=[vc[x] for x in labels], hole=.62, sort=False,
                               marker=dict(colors=[SENT_COLORS[x] for x in labels], line=dict(color="#fff", width=2))))
        fig.update_layout(title="Cảm xúc trong nội dung")
        chart(fig, 300)
    with b:
        ac = out.khia_canh.str.split("; ").explode().replace("", pd.NA).dropna().value_counts().head(10)
        fig = go.Figure(go.Bar(x=ac.values, y=ac.index, orientation="h", marker_color=PRIMARY))
        fig.update_layout(title="Khía cạnh được đề cập (+ tích cực, − tiêu cực)", yaxis=dict(autorange="reversed"))
        chart(fig, 300)
    view = out[list(BATCH_COLS)].rename(columns=BATCH_COLS)
    st.dataframe(view, hide_index=True, width="stretch", height=360)
    st.download_button("Tải kết quả (CSV)", view.to_csv(index=False).encode("utf-8-sig"), "ket_qua_phan_tich_review.csv", "text/csv")


def model_info(cfg):
    m = cfg.get("test_metrics", {})
    with st.expander("Độ tin cậy của mô hình"):
        c = st.columns(3)
        c[0].metric("Cảm xúc trong nội dung", f"{m.get('sentiment_accuracy', 0):.0%}", help=f"Accuracy; macro-F1 {m.get('sentiment_macro_f1', 0):.2f}")
        c[1].metric("Nhận diện khía cạnh", f"{m.get('aspect_micro_f1', 0):.2f}", help="Micro-F1")
        c[2].metric("Cảm xúc theo khía cạnh", f"{m.get('absa_accuracy', 0):.0%}", help="Accuracy khi khía cạnh đã đúng")
        st.caption(f"Đo trên 150 review kiểm tra gán nhãn thủ công (tổng {cfg.get('n_labeled', 600)} review gán nhãn). "
                   "Nhóm Trung tính có rất ít mẫu nên kết quả cho nhóm này kém tin cậy hơn.")


def render():
    st.markdown('<div class="demo-hero"><div class="page-eyebrow">Ứng dụng mô hình</div>'
                '<h1 class="page-title">Phân tích một review khách hàng</h1>'
                '<p class="page-sub">Nhập nội dung review và điểm sao (nếu có). Mô hình đã huấn luyện sẽ cho biết cảm xúc, '
                'các khía cạnh được đề cập, cảm xúc từng khía cạnh và kiểm tra điểm sao có khớp nội dung không.</p>'
                '<div class="steps"><span class="step"><b>1</b>Nhập hoặc chọn review mẫu</span>'
                '<span class="step"><b>2</b>Chọn điểm sao</span><span class="step"><b>3</b>Bấm Phân tích review</span></div></div>',
                unsafe_allow_html=True)
    _, _, cfg, _ = load_models()
    tab1, tab2 = st.tabs(["Một review", "Nhiều review (CSV)"])
    with tab1:
        single_review()
    with tab2:
        batch_reviews()
    model_info(cfg)
