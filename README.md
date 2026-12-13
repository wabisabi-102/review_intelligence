# Customer Review Intelligence Platform

> Website trực tuyến: https://review-intelligence-platform.streamlit.app

Website phân tích review khách hàng, xây dựng từ đồ án *Khoa học dữ liệu ứng dụng*. Dữ liệu huấn luyện và minh họa: bộ dữ liệu công khai Olist Brazilian E-Commerce (Kaggle), review tiếng Bồ Đào Nha.
Website chỉ **nạp mô hình đã huấn luyện** trong thư mục `models/`, không huấn luyện lại và không cần Google Colab.

## Chức năng
| Trang | Nội dung |
|---|---|
| Dashboard | Phân bố cảm xúc theo nội dung, khía cạnh được nhắc tới, tỷ lệ khen/chê, xu hướng phàn nàn theo tháng |
| Review Prediction | Phân tích 1 review hoặc file CSV: cảm xúc tổng thể, khía cạnh, cảm xúc từng khía cạnh, độ tin cậy, cảnh báo số sao trái ngược nội dung; hỗ trợ tiếng Việt/Anh qua dịch máy |
| Customer Review Analysis | Vấn đề nên ưu tiên, tần suất và tỷ lệ khen/chê từng khía cạnh, từ khóa, review đại diện, theo danh mục |
| Data Analysis | Đơn hàng/doanh thu theo tháng, giao trễ và điểm đánh giá, danh mục, bang |

## Cấu trúc
```
review_intelligence/
├── app/
│   ├── app.py                 # điểm chạy chính, thanh điều hướng
│   ├── views/                 # 4 trang: dashboard, prediction, analysis, data_analysis
│   ├── components/ui.py       # banner, thẻ KPI, theme Plotly
│   ├── utils/model.py         # nạp mô hình, hàm dự đoán
│   ├── utils/translate.py     # nhận diện ngôn ngữ + dịch sang tiếng Bồ Đào Nha
│   ├── assets/style.css       # giao diện xanh mint / trắng / kem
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
Chạy lại notebook (Câu 3.8 và Câu 4) rồi chạy Cell 4.5–4.6 tạo và tải `review_intelligence_web.zip`; upload các file thay đổi lên repo này (Add file → Upload files), Streamlit Cloud tự triển khai lại sau vài phút.

## Lưu ý
- Dịch tiếng Việt/Anh dùng `deep-translator` (Google Translate, dự phòng MyMemory; không cần API key). Khi dịch lỗi, website báo và vẫn cho phân tích review tiếng Bồ Đào Nha. Kết quả qua dịch máy chưa được kiểm chứng độ chính xác.
- Mô hình cảm xúc/khía cạnh học từ 600 review gán nhãn thủ công nên còn sai số, đặc biệt với lớp Trung tính.
