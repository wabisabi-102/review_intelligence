# Customer Review Intelligence Platform

> Website trực tuyến: https://review-intelligence-platform.streamlit.app

Ứng dụng phân tích phản hồi khách hàng bằng mô hình Machine Learning, xây dựng từ đồ án *Khoa học dữ liệu ứng dụng*. Dữ liệu huấn luyện và minh họa: bộ dữ liệu công khai Olist Brazilian E-Commerce (Kaggle), review tiếng Bồ Đào Nha.
Website chỉ **nạp mô hình đã huấn luyện** trong thư mục `models/`, không huấn luyện lại và không cần Google Colab.

## Chức năng
| Trang | Nội dung |
|---|---|
| Phân tích review (trang chính) | Nhập 1 review (tiếng Bồ Đào Nha, Việt hoặc Anh) và điểm sao: cảm xúc trong nội dung, mức độ hài lòng, khía cạnh được đề cập, cảm xúc từng khía cạnh, cảnh báo điểm sao không khớp nội dung. Phân tích hàng loạt từ file CSV |
| Tổng quan | Quy mô dữ liệu, phân bố điểm sao, cảm xúc trong nội dung, phát hiện nổi bật, thời gian giao hàng và mức độ hài lòng |
| Phân tích phản hồi | Khía cạnh được đề cập, tỷ lệ tích cực / tiêu cực theo khía cạnh, vấn đề được phản ánh nhiều nhất, xu hướng theo tháng, giao đúng hạn và giao trễ, danh mục sản phẩm, từ khóa đặc trưng |

## Cấu trúc
```
review_intelligence/
├── app/
│   ├── app.py                 # điểm chạy chính, thanh điều hướng
│   ├── views/                 # 3 trang: prediction (Phân tích review), dashboard (Tổng quan), analysis (Phân tích phản hồi)
│   ├── components/ui.py       # tiêu đề trang, thẻ số liệu, theme Plotly
│   ├── utils/model.py         # nạp mô hình, hàm dự đoán
│   ├── utils/translate.py     # nhận diện ngôn ngữ + dịch sang tiếng Bồ Đào Nha
│   ├── assets/style.css       # giao diện Soft Blue, font Be Vietnam Pro
│   ├── data/                  # bảng tổng hợp cho dashboard (tạo từ notebook, không chứa dữ liệu gốc)
│   ├── review_nlp.py          # logic phân tích khía cạnh/cảm xúc (dùng chung với notebook)
│   └── text_utils.py          # hàm chuẩn hóa văn bản (dùng chung với notebook)
├── models/                    # 6 file mô hình + cấu hình do notebook tạo
├── data/manual_labels.csv     # 600 nhãn gán tay dùng để huấn luyện (website không dùng)
├── .streamlit/config.toml
├── requirements.txt
└── README.md
```

## Chạy trên máy
```bash
pip install -r requirements.txt
streamlit run app/app.py
```

## Triển khai Streamlit Community Cloud (miễn phí)
1. Vào https://share.streamlit.io → **Create app** → chọn repository này, nhánh `main`, file chính `app/app.py`.
2. Trong **Advanced settings** chọn Python 3.13 (đúng phiên bản ghi ở đầu `requirements.txt`) → **Deploy**.
3. Website chạy độc lập với Colab; khi tắt Colab, link vẫn hoạt động.

## Cập nhật website
Mã nguồn giao diện được phát triển trực tiếp trong repo này. Khi chạy lại notebook (Câu 3.8) để cập nhật mô hình hoặc bảng tổng hợp, chỉ cần upload các file trong `models/` và `app/data/` thay đổi; Streamlit Cloud tự triển khai lại sau khoảng 1 phút.

## Lưu ý
- Dịch tiếng Việt/Anh dùng `deep-translator` (Google Translate, dự phòng MyMemory; không cần API key). Khi dịch lỗi, website báo và vẫn cho phân tích review tiếng Bồ Đào Nha. Kết quả qua dịch máy chưa được kiểm chứng độ chính xác.
- Mô hình cảm xúc/khía cạnh học từ 600 review gán nhãn thủ công nên còn sai số, đặc biệt với lớp Trung tính.
