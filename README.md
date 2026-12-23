<div align="center">

# Chấm điểm bình luận app học ngoại ngữ

**Phân tích cảm xúc theo khía cạnh trên 30.000 đánh giá tiếng Việt từ Google Play**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-ViSoBERT-EE4C2C?logo=pytorch&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-TF--IDF-F7931E?logo=scikitlearn&logoColor=white)

### [Dùng thử trên trình duyệt](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/)

[Kết quả](#kết-quả) · [Dữ liệu](#dữ-liệu) · [Cách hoạt động](#cách-hoạt-động) · [Cài đặt](#cài-đặt) · [Hạn chế](#hạn-chế)

<img src="assets/web-demo.png" width="860" alt="Trang web chấm điểm một bình luận theo ba khía cạnh và gạch chân từ ảnh hưởng">

</div>

Số sao trên Google Play không cho biết người dùng đang nói về **bài học**, **ứng dụng** hay **giá tiền**. Dự án này đọc một bình luận tiếng Việt, kể cả teencode và emoji, rồi cho điểm 1–5 riêng từng phần:

| Bình luận | Bài học | Ứng dụng | Chi phí |
|---|:-:|:-:|:-:|
| *Bài học hay nhưng gói pro đắt quá* | 4 | – | 2 |
| *app lag, ko vào đc* | – | 1 | – |

**Trang web làm được gì**

- Chấm một câu và gạch chân những từ kéo điểm lên hoặc xuống
- Chấm hàng loạt từ tệp CSV hoặc TXT, tải kết quả về
- Xem người dùng khen chê gì ở năm ứng dụng ELSA Speak, Duolingo, LingoDeer, Cake và Memrise
- Chạy hoàn toàn trong trình duyệt bằng mô hình nặng 0,8 MB, không gửi bình luận đi đâu

## Kết quả

Đo trên 5.658 bình luận với 3.731 nội dung khác nhau, **không nội dung nào xuất hiện khi huấn luyện**. Mỗi nội dung chỉ được tính một lần, dù nó lặp lại bao nhiêu lần trong dữ liệu.

| Mô hình | F1, 3 mức | Đúng 3 mức | Đúng 5 mức | Lệch tối đa 1 điểm | Huấn luyện (2 nhân CPU) |
|---|:-:|:-:|:-:|:-:|--:|
| **ViSoBERT** | **71,8** (70,3–73,1) | 79,6 | 63,2 (61,8–64,5) | 89,9 | 34 phút |
| **Logistic Regression** (đang chạy trên web) | 70,5 (69,1–71,8) | 79,1 | 61,6 (60,3–62,9) | 89,2 | 10 giây |
| Bi-GRU | 69,4 (67,9–70,8) | 78,3 | 60,2 (59,0–61,5) | 88,1 | 44 giây |
| TextCNN | 68,8 (67,2–70,2) | 77,6 | 59,2 (57,9–60,5) | 88,0 | 34 giây |
| Bi-LSTM | 68,8 (67,3–70,3) | 78,5 | 59,9 (58,7–61,3) | 88,2 | 32 giây |
| Linear SVM | 67,7 (66,2–69,0) | 76,2 | 59,4 (58,1–60,7) | 86,8 | 9 giây |
| *Luôn đoán lớp đông nhất* | 43,0 (42,0–44,1) | 72,2 | 47,5 (46,1–48,9) | 72,6 | – |

<sub>"3 mức" gộp điểm thành tệ (1–2), bình thường (3) và tốt (4–5). Trong ngoặc là khoảng tin cậy 95%, bootstrap theo nội dung bình luận.</sub>

![So sánh các mô hình](reports/figures/model_comparison.png)

ViSoBERT đứng đầu và điểm validation vẫn còn tăng ở epoch cuối, nên huấn luyện thêm trên GPU có thể tốt hơn. Logistic Regression theo sát phía sau dù chỉ mất vài giây, và vượt cả ba mạng nơ-ron học từ đầu. Khoảng tin cậy của hai mô hình đầu bảng còn chồng lên nhau.

### Vì sao điểm thấp hơn bản đầu

Bản đầu của đồ án báo cáo SVM đạt 64,5% và PhoBERT đạt 69,3%. Khi rà lại, dữ liệu đã được nhân bản **trước** khi chia tập, nên 79% câu kiểm tra nằm sẵn trong tập huấn luyện.

![Ảnh hưởng của rò rỉ dữ liệu](reports/figures/leakage.png)

Cùng mô hình SVM đó, khi gặp câu mới chỉ còn 54,0%. Pipeline mới kéo lại lên 62,5% trên đúng tập câu ấy. Biểu đồ này đếm theo từng dòng như bản đầu, nên lệch nhẹ so với bảng trên. Số liệu gốc và các lỗi đã sửa nằm ở [reports/BAN_DAU.md](reports/BAN_DAU.md).

### Trần của bài toán

Nhãn trong dữ liệu không hoàn toàn nhất quán. Với những câu lặp lại giống hệt nhau, nhãn chỉ trùng với nhãn phổ biến nhất **72%** số lần: "ok" lúc là 3 điểm, lúc là 4 điểm.

![Cùng một câu nhưng nhãn khác nhau](reports/figures/label_noise.png)

Vì vậy, độ chính xác ở thang 5 mức khó có thể tăng nhiều nếu không gán nhãn lại. Nhóm 3 mức đáng tin hơn khi dùng thực tế.

<details>
<summary><b>Ma trận nhầm lẫn và quá trình huấn luyện</b></summary>

![Ma trận nhầm lẫn](reports/figures/confusion_matrix.png)

![Quá trình huấn luyện](reports/figures/training_curves.png)

</details>

## Dữ liệu

30.000 bình luận do nhóm tự thu thập bằng `google-play-scraper`: 7.000 cho mỗi ứng dụng ELSA Speak, Duolingo, LingoDeer, Cake và 2.000 cho Memrise.

![Phân bố nhãn](reports/figures/label_distribution.png)

![Cảm xúc theo ứng dụng](reports/figures/app_sentiment.png)

Bài học được khen nhiều nhất. Chi phí chỉ được nhắc tới trong 8% bình luận, nhưng đã nhắc thì đa số là chê.

| Tệp trong `data/` | Số dòng | Nội dung |
|---|--:|---|
| `30000_data_gop_hoan_hao.csv` | 30.000 | Bình luận và nhãn ba khía cạnh. **Bản 2 chỉ dùng tệp này** |
| `DATA_CLEANED.csv` | 29.317 | Bản đầu, sau tiền xử lý |
| `DATA_TRAIN_AUGMENTED2.csv` | 75.540 | Bản đầu, sau tăng cường |
| `comments.csv` | 30.000 | Bình luận thô, đã mất dấu tiếng Việt khi lưu |

Nhãn: `1` rất tệ, `2` tệ, `3` bình thường, `4` tốt, `5` rất tốt, `-1` không nhắc tới.

## Cách hoạt động

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="reports/figures/review-scorer-pipeline-dark.svg">
  <img src="reports/figures/review-scorer-pipeline.svg" alt="Bình luận được chuẩn hóa, chuyển thành TF-IDF rồi ba bộ phân loại chấm bài học, ứng dụng và chi phí" width="100%">
</picture>

- **Chia tập theo nội dung.** Mọi bình luận giống nhau sau chuẩn hóa nằm chung một tập (70% huấn luyện, 10% validation, 20% kiểm tra, tính theo số nội dung).
- **Giữ lại chữ "hay".** Bản đầu coi "hay" là stopword và xóa nó, trong khi đây là từ khen phổ biến nhất, có trong 5.618 bình luận.
- **Ba đầu ra riêng.** Mỗi khía cạnh là một bài toán 6 lớp, gồm "không nhắc tới" và năm mức điểm. Các mạng nơ-ron dùng chung một encoder.
- **Python và web cho cùng kết quả.** Trọng số được nén về int8 và kiểm thử tự động đối chiếu hai phía trên 60 câu.

Trang web dùng Logistic Regression vì nó nhẹ, giải thích được từng từ và chạy tức thì. So với ViSoBERT, nó kém 1,3 điểm F1 nhưng nhỏ hơn hàng trăm lần.

## Cài đặt

```bash
git clone https://github.com/Khanhnlenguyen/vietnamese-absa-language-apps.git
cd vietnamese-absa-language-apps
pip install -e .
python -m absa.predict "Bài học hay nhưng gói pro đắt quá"
```

Dùng trong mã Python:

```python
from absa.predict import Predictor

Predictor().predict("app lag, ko vào đc")
# {"Lesson_Quality": -1, "App_Performance": 1, "Cost": -1}
```

Xem web trên máy: mở `docs/index.html` bằng trình duyệt.

### Chạy lại toàn bộ thí nghiệm

```bash
pip install -e ".[train,dev]"
python scripts/run_experiments.py      # kiểm toán, mô hình tuyến tính và mạng nơ-ron, khoảng 5 phút trên CPU
python scripts/train_transformer.py    # ViSoBERT, nên có GPU
python scripts/export_web.py           # xuất trọng số và số liệu cho web
python scripts/make_figures.py         # vẽ lại biểu đồ
pytest                                 # kiểm thử, cần thêm Node.js để đối chiếu với web
```

## Cấu trúc

```text
├── docs/              Trang web, triển khai bằng GitHub Pages
├── src/absa/          Chuẩn hóa văn bản, chia tập, mô hình, chỉ số, dự đoán
├── scripts/           Huấn luyện, xuất web, vẽ biểu đồ
├── tests/             Kiểm thử, gồm đối chiếu Python với JavaScript
├── reports/           Kết quả từng mô hình, biểu đồ, số liệu bản đầu
├── data/              Dữ liệu
├── notebooks/         Notebook thu thập dữ liệu và huấn luyện của bản đầu
├── slides/            Slide báo cáo của bản đầu
└── models/            Tokenizer Keras của bản đầu
```

`notebooks/Crawl_Data.ipynb` đọc khóa Gemini từ biến môi trường `GOOGLE_API_KEY`. Không ghi khóa trực tiếp vào notebook.

## Hạn chế

- **Nhãn nhiễu.** Nhãn do nhóm gán, có hỗ trợ của LLM và chỉ kiểm tra theo mẫu. Muốn tăng độ chính xác, nên gán nhãn lại trước khi đổi mô hình.
- **Chưa hiểu mỉa mai và câu phủ định phức tạp.** Mô hình web chỉ nhìn các cụm từ gần nhau.
- **Điểm 4 và 5 hay lẫn nhau**, còn khen về chi phí thì có quá ít mẫu (237) để đánh giá chắc chắn.
- **Dữ liệu là ảnh chụp tại thời điểm thu thập** (đầu 2026), không phản ánh chất lượng hiện tại của các ứng dụng.

## Nhóm thực hiện

Nguyễn Lê Nguyên Khánh, Huỳnh Quốc Anh, Trần Quang Hưng. Lớp DHKHMT19A, Khoa Công nghệ Thông tin, Trường Đại học Công nghiệp TP.HCM.

Giảng viên hướng dẫn: TS. Đặng Thị Phúc. Môn Học sâu.

## Tham khảo

- Nguyen và cộng sự (2023). *ViSoBERT: A Pre-Trained Language Model for Vietnamese Social Media Text Processing.* EMNLP 2023. [Mô hình](https://huggingface.co/uitnlp/visobert)
- Nguyen, D. Q., & Nguyen, A. T. (2020). *PhoBERT: Pre-trained language models for Vietnamese.* Findings of EMNLP 2020.
- Phông chữ [Lexend](https://www.lexend.com/) và [Patrick Hand](https://fonts.google.com/specimen/Patrick+Hand), giấy phép SIL Open Font License 1.1.

Dự án phục vụ học tập. Nội dung bình luận thuộc về người dùng đã đăng trên Google Play.
