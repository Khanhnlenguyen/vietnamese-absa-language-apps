<div align="center">

# Đài quan sát app học ngoại ngữ

**AI đọc 282.000 bình luận tiếng Việt để trả lời: người học khen gì, chê gì, và từ khi nào**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-ViSoBERT-EE4C2C?logo=pytorch&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-TF--IDF-F7931E?logo=scikitlearn&logoColor=white)
![Web](https://img.shields.io/badge/Web-GitHub%20Pages-222?logo=github&logoColor=white)

### [Mở đài quan sát](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/dai-quan-sat.html) · [Chấm thử một bình luận](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/)

[Phát hiện](#phát-hiện-chính) · [Kết quả mô hình](#kết-quả-mô-hình) · [Cách hoạt động](#cách-hoạt-động) · [Dữ liệu](#dữ-liệu) · [Cài đặt](#cài-đặt) · [Hạn chế](#hạn-chế)

<a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/dai-quan-sat.html"><img src="assets/observatory-demo.png" width="860" alt="Trang đài quan sát với sổ điểm 20 ứng dụng theo quý"></a>

</div>

Số sao trên Google Play không cho biết người dùng đang nói về **bài học**, **ứng dụng** hay **giá tiền**. Dự án này huấn luyện mô hình đọc bình luận tiếng Việt, kể cả teencode và emoji, rồi dùng nó để theo dõi 20 app học ngoại ngữ từ 2019 đến 2026.

| | |
|---|---|
| **Đài quan sát** | Xu hướng theo quý, chủ đề bị chê, các đợt người dùng nổi giận, so sánh hai app |
| **Chấm điểm** | Gõ một câu hoặc mở tệp CSV, nhận điểm 1–5 cho từng khía cạnh và biết từ nào kéo điểm lên, xuống |
| **Chạy tại chỗ** | Mô hình 0,9 MB chạy ngay trong trình duyệt, không cần máy chủ, không gửi bình luận đi đâu |

Ví dụ mô hình chấm:

| Bình luận | Bài học | Ứng dụng | Chi phí |
|---|:-:|:-:|:-:|
| *Bài học hay nhưng gói pro đắt quá* | 4 | – | 2 |
| *app lag, ko vào đc* | – | 1 | – |

<details>
<summary><b>Ảnh trang chấm điểm</b></summary>

<img src="assets/web-demo.png" width="860" alt="Trang chấm điểm một bình luận theo ba khía cạnh và gạch chân từ ảnh hưởng">

</details>

## Phát hiện chính

**1. Chuyện tiền bạc là lý do bị chê số một ở 13 trong 20 app.** Trong 35.375 lời chê, 17% nhắc tới việc phải trả tiền và 14% nhắc tới lỗi hoặc lag.

**2. Một bản cập nhật có thể làm mất lòng người dùng chỉ trong một tháng.** Tháng 8/2022, tỷ lệ 1–2 sao của Quizlet nhảy từ 4% lên 72%, kèm hàng loạt yêu cầu trả lại bản cũ.

![Quizlet tháng 8/2022](reports/figures/event_quizlet.png)

**3. Chỉ nhìn số sao sẽ bỏ sót khoảng 3/10 lời chê.** Nhiều người vẫn cho 4–5 sao rồi mới viết điều họ không hài lòng.

![Lời chê theo số sao](reports/figures/hidden_complaints.png)

**4. Không phải đợt chê nào cũng do app tệ đi.** Tháng 4/2021, LingoDeer nhận 65 đánh giá 1–2 sao chỉ trong một ngày, một số người nhắc tới một video TikTok.

<details>
<summary><b>Toàn cảnh 20 app theo quý</b></summary>

![Sổ điểm 20 app](reports/figures/observatory_heatmap.png)

</details>

## Kết quả mô hình

Đo trên 5.658 bình luận với 3.731 nội dung khác nhau, **không nội dung nào xuất hiện khi huấn luyện**. Mỗi nội dung chỉ được tính một lần, dù nó lặp lại bao nhiêu lần trong dữ liệu.

| Mô hình | F1, 3 mức | Đúng 3 mức | Đúng 5 mức | Lệch tối đa 1 điểm |
|---|:-:|:-:|:-:|:-:|
| **Bản chưng cất (chạy trên web)** | **72,6** (71,1–74,0) | **81,2** | **64,4** (63,0–65,7) | **90,3** |
| ViSoBERT | 71,8 (70,3–73,1) | 79,6 | 63,2 (61,8–64,5) | 89,9 |
| Logistic Regression | 70,5 (69,1–71,8) | 79,1 | 61,6 (60,3–62,9) | 89,2 |
| Bi-GRU | 69,4 (67,9–70,8) | 78,3 | 60,2 (59,0–61,5) | 88,1 |
| TextCNN | 68,8 (67,2–70,2) | 77,6 | 59,2 (57,9–60,5) | 88,0 |
| Bi-LSTM | 68,8 (67,3–70,3) | 78,5 | 59,9 (58,7–61,3) | 88,2 |
| Linear SVM | 67,7 (66,2–69,0) | 76,2 | 59,4 (58,1–60,7) | 86,8 |
| *Luôn đoán lớp đông nhất* | 43,0 (42,0–44,1) | 72,2 | 47,5 (46,1–48,9) | 72,6 |

<sub>"3 mức" gộp điểm thành tệ (1–2), bình thường (3) và tốt (4–5). Trong ngoặc là khoảng tin cậy 95%, bootstrap theo nội dung bình luận.</sub>

**Mô hình nhỏ trên web đạt kết quả ngang ViSoBERT**, dù nhẹ hơn khoảng 400 lần. Nó học lại từ điểm mà ViSoBERT chấm cho 143.019 bình luận chưa có nhãn (chưng cất tri thức). Khoảng tin cậy của hai mô hình chồng lên nhau nên chưa thể nói bên nào tốt hơn hẳn.

**Kiểm chứng độc lập:** trên 129.060 bình luận mới, điểm của ViSoBERT phân biệt đánh giá 4–5 sao với 1–2 sao có AUC **0,944**, của mô hình web là **0,946**. Số sao không hề được dùng khi huấn luyện.

![So sánh các mô hình](reports/figures/model_comparison.png)

<details>
<summary><b>Ma trận nhầm lẫn và quá trình huấn luyện</b></summary>

![Ma trận nhầm lẫn](reports/figures/confusion_matrix.png)

![Quá trình huấn luyện](reports/figures/training_curves.png)

</details>

### Vì sao điểm thấp hơn báo cáo đầu tiên

Bản đầu của đồ án báo cáo SVM đạt 64,5% và PhoBERT đạt 69,3%. Khi rà lại, dữ liệu đã được nhân bản **trước** khi chia tập, nên 79% câu kiểm tra nằm sẵn trong tập huấn luyện.

![Ảnh hưởng của rò rỉ dữ liệu](reports/figures/leakage.png)

Cùng mô hình SVM đó, khi gặp câu mới chỉ còn 54,0%. Biểu đồ này đếm theo từng dòng như bản đầu, nên lệch nhẹ so với bảng trên. Số liệu gốc và các lỗi đã sửa nằm ở [reports/BAN_DAU.md](reports/BAN_DAU.md).

### Trần của bài toán

Nhãn trong dữ liệu không hoàn toàn nhất quán. Với những câu lặp lại giống hệt nhau, nhãn chỉ trùng với nhãn phổ biến nhất **72%** số lần: "ok" lúc là 3 điểm, lúc là 4 điểm. Vì vậy nhóm 3 mức đáng tin hơn thang 5 mức khi dùng thực tế.

![Cùng một câu nhưng nhãn khác nhau](reports/figures/label_noise.png)

## Cách hoạt động

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="reports/figures/system-overview-dark.svg">
  <img src="reports/figures/system-overview.svg" alt="Bình luận đã gán nhãn dạy ViSoBERT. ViSoBERT chấm 282 nghìn bình luận mới, kết quả dùng để dạy mô hình nhỏ chạy trên web và để tổng hợp thành đài quan sát" width="100%">
</picture>

Khi bạn gõ một bình luận trên web, nó đi qua các bước sau:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="reports/figures/review-scorer-pipeline-dark.svg">
  <img src="reports/figures/review-scorer-pipeline.svg" alt="Bình luận được chuẩn hóa, chuyển thành TF-IDF rồi ba bộ phân loại chấm bài học, ứng dụng và chi phí" width="100%">
</picture>

- **Chia tập theo nội dung.** Mọi bình luận giống nhau sau chuẩn hóa nằm chung một tập (70% huấn luyện, 10% validation, 20% kiểm tra, tính theo số nội dung).
- **Giữ lại chữ "hay".** Bản đầu coi "hay" là stopword và xóa nó, trong khi đây là từ khen phổ biến nhất, có trong 5.618 bình luận.
- **Phát hiện đợt chê bằng thống kê.** Mỗi tháng được so với sáu tháng trước bằng kiểm định hai tỷ lệ, chỉ ghi nhận khi z > 4 và có ít nhất 20 đánh giá thấp.
- **Python và web cho cùng kết quả.** Kiểm thử tự động đối chiếu hai phía trên 60 câu.

Chi tiết: [thẻ mô hình](reports/MODEL_CARD.md) và [thẻ dữ liệu](reports/DATA_CARD.md).

## Dữ liệu

| Bộ | Số bình luận | Ứng dụng | Nhãn | Trong repo |
|---|--:|:-:|---|---|
| Đã gán nhãn | 30.000 | 5 | điểm ba khía cạnh | có |
| Đài quan sát | 281.882 | 20 | số sao, điểm do mô hình chấm | chỉ số liệu tổng hợp |

![Phân bố nhãn](reports/figures/label_distribution.png)

<details>
<summary><b>Các tệp trong <code>data/</code> và cảm xúc theo app của bộ đã gán nhãn</b></summary>

| Tệp | Số dòng | Nội dung |
|---|--:|---|
| `30000_data_gop_hoan_hao.csv` | 30.000 | Bình luận và nhãn ba khía cạnh. **Bản hiện tại chỉ dùng tệp này** |
| `DATA_CLEANED.csv` | 29.317 | Bản đầu, sau tiền xử lý |
| `DATA_TRAIN_AUGMENTED2.csv` | 75.540 | Bản đầu, sau tăng cường |
| `comments.csv` | 30.000 | Bình luận thô, đã mất dấu tiếng Việt khi lưu |

Nhãn: `1` rất tệ, `2` tệ, `3` bình thường, `4` tốt, `5` rất tốt, `-1` không nhắc tới.

![Cảm xúc theo ứng dụng](reports/figures/app_sentiment.png)

</details>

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

Xem web trên máy: mở `docs/index.html` hoặc `docs/dai-quan-sat.html` bằng trình duyệt.

### Chạy lại từ đầu

```bash
pip install -e ".[train,observatory,dev]"

# 1. Thí nghiệm trên dữ liệu đã gán nhãn
python scripts/run_experiments.py                              # khoảng 5 phút trên CPU
python scripts/train_transformer.py --checkpoint visobert.pt   # nên có GPU

# 2. Đài quan sát
python scripts/crawl_reviews.py                                # khoảng 5 phút
python scripts/score_reviews.py --weights visobert.pt.best     # khoảng 30 phút trên CPU
python scripts/build_observatory.py

# 3. Mô hình web, số liệu và biểu đồ
python scripts/distill.py
python scripts/export_web.py
python scripts/make_figures.py
pytest                                                         # cần thêm Node.js để đối chiếu với web
```

## Cấu trúc

```text
├── docs/              Trang web, triển khai bằng GitHub Pages
├── src/absa/          Chuẩn hóa văn bản, chia tập, mô hình, chủ đề, chỉ số, dự đoán
├── scripts/           Thu thập, huấn luyện, chưng cất, tổng hợp, vẽ biểu đồ
├── tests/             Kiểm thử, gồm đối chiếu Python với JavaScript
├── reports/           Kết quả từng mô hình, biểu đồ, thẻ mô hình và thẻ dữ liệu
├── data/              Dữ liệu đã gán nhãn
├── notebooks/         Notebook của bản đầu
├── slides/            Slide báo cáo của bản đầu
└── models/            Tokenizer Keras của bản đầu
```

`notebooks/Crawl_Data.ipynb` đọc khóa Gemini từ biến môi trường `GOOGLE_API_KEY`. Không ghi khóa trực tiếp vào notebook.

## Hạn chế

- **Nhãn nhiễu.** Nhãn do nhóm gán, có hỗ trợ của LLM và chỉ kiểm tra theo mẫu. Muốn tăng độ chính xác, nên gán nhãn lại trước khi đổi mô hình.
- **Mô hình nhầm với câu đùa và lời khen nói ngược.** Đọc 60 câu bị đánh dấu là chê trong nhóm 4–5 sao thì 53 câu đúng là phàn nàn.
- **Người viết bình luận không đại diện cho mọi người dùng**, và Google Play có thể đã gỡ bớt bình luận cũ.
- **Duolingo chỉ có khoảng 13 tháng gần nhất**, vì số bình luận quá lớn.
- **Chủ đề bắt bằng từ khóa** nên có câu bị bỏ sót hoặc xếp nhầm.

## Nhóm thực hiện

Nguyễn Lê Nguyên Khánh, Huỳnh Quốc Anh, Trần Quang Hưng. Lớp DHKHMT19A, Khoa Công nghệ Thông tin, Trường Đại học Công nghiệp TP.HCM.

Giảng viên hướng dẫn: TS. Đặng Thị Phúc. Môn Học sâu.

## Tham khảo

- Nguyen và cộng sự (2023). *ViSoBERT: A Pre-Trained Language Model for Vietnamese Social Media Text Processing.* EMNLP 2023. [Mô hình](https://huggingface.co/uitnlp/visobert)
- Nguyen, D. Q., & Nguyen, A. T. (2020). *PhoBERT: Pre-trained language models for Vietnamese.* Findings of EMNLP 2020.
- Hinton, G., Vinyals, O., & Dean, J. (2015). *Distilling the Knowledge in a Neural Network.* arXiv:1503.02531.
- Phông chữ [Lexend](https://www.lexend.com/) và [Patrick Hand](https://fonts.google.com/specimen/Patrick+Hand), giấy phép SIL Open Font License 1.1.

Dự án phục vụ học tập, không liên kết với các ứng dụng được nhắc tới. Nội dung bình luận thuộc về người dùng đã đăng trên Google Play.
