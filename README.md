# 📊 Vietnamese E-commerce Product Quality Drift Monitoring via Customer Sentiment Analysis
### *Hệ thống Giám sát Biến động Chất lượng Sản phẩm Thương mại Điện tử Việt Nam thông qua Phân tích Cảm xúc Khách hàng*

Dự án xây dựng một **End-to-End NLP & Data Pipeline** hoàn chỉnh: từ thu thập dữ liệu đánh giá thực tế, làm sạch nhiễu đa tầng, phân loại cảm xúc bằng mô hình ngôn ngữ tiếng Việt (**PhoBERT**), phát hiện điểm suy giảm chất lượng theo chuỗi thời gian (**Quality Drift Detection**) đến trực quan hóa cảnh báo trên giao diện Dashboard tương tác.

---

## 🎯 Mục tiêu & Bài toán giải quyết
* **Giám sát chất lượng sản phẩm theo thời gian thực:** Phát hiện sớm các đợt sụt giảm điểm đánh giá hoặc bùng nổ bình luận tiêu cực bất thường (ví dụ: lỗi lô hàng mới, cập nhật phần mềm gây lỗi, suy giảm chất lượng dịch vụ).
* **Lọc nhiễu đặc thù TMĐT Việt Nam:** Loại bỏ bình luận spam nhận xu, teencode, bình luận trùng lặp và sự mâu thuẫn giữa số sao đánh giá với nội dung văn bản.
* **Truy vết nguyên nhân gốc rễ (Root Cause Extraction):** Tự động trích xuất khía cạnh bị chê (*Chất lượng sản phẩm, Đóng gói & Giao hàng, Thái độ phục vụ, Giá cả*) và cụm từ khóa tiêu cực nổi bật tại mỗi thời điểm cảnh báo.

---

## 🛠️ Công nghệ sử dụng (Tech Stack)

* **Ngôn ngữ lập trình:** Python 3.10
* **Thu thập dữ liệu (Web Scraping):** Playwright, BeautifulSoup4, Requests
* **Xử lý & Phân tích dữ liệu (Data Processing & EDA):** Pandas, NumPy, Scikit-learn (TF-IDF, Cosine Similarity), Underthesea / PyVi (Tách từ tiếng Việt)
* **Mô hình AI & NLP:** PyTorch, Hugging Face Transformers (`vinai/phobert-base-v2`, `vietnamese-sbert`)
* **Phát hiện biến động (Drift Detection):** Thống kê chuỗi thời gian (Weekly/Monthly Aggregation, Moving Average, Z-score, Threshold Alerts)
* **Trực quan hóa & Triển khai (Dashboard & Deployment):** Streamlit, Plotly, Hugging Face Hub, Streamlit Community Cloud
* **Quản lý mã nguồn & Môi trường:** Git, GitHub, Virtual Environment (`venv`)

---

## 📁 Cấu trúc thư mục dự án

```text
ecommerce-quality-drift-monitor/
├── app/                  # Mã nguồn giao diện Dashboard tương tác (Streamlit)
├── data/
│   ├── raw/              # Dữ liệu đánh giá thô thu thập từ Thế Giới Di Động (.csv)
│   ├── processed/        # Dữ liệu sau khi làm sạch 3 tầng và chuẩn hóa tiếng Việt
│   └── labeled/          # Tập dữ liệu chuẩn (Golden Dataset) gán nhãn thủ công
├── models/               # Cấu hình huấn luyện và trọng số mô hình AI
├── notebooks/            # Jupyter Notebooks phục vụ EDA, thử nghiệm Baseline & PhoBERT
├── src/
│   ├── crawler/          # Module thu thập dữ liệu tự động (tgdd_crawler.py)
│   ├── preprocessing/    # Module làm sạch dữ liệu và lọc nhiễu đa tầng
│   ├── models/           # Pipeline huấn luyện và suy luận (predict.py)
│   └── drift/            # Thuật toán tổng hợp chuỗi thời gian & phát hiện Drift
├── PRJ AI.md             # Lộ trình triển khai chi tiết 12 tuần
└── README.md             # Tài liệu tổng quan dự án
```
---

## 👨‍💻 Người thực hiện (Author)

* **Họ và tên:** Huỳnh Viết Chung
* **Học vấn:** Khoa Công nghệ Thông tin – Trường Đại học Công Nghệ Kỹ thuật TP. Hồ Chí Minh (HCMUTE)
* **Định hướng:** Machine Learning, Computer Vision & AI Agent Engineering
* **GitHub:** [github.com/huynhvietchung](https://github.com/huynhvietchung)