<div align="center">

<h1>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="reports/figures/cover-dark.svg">
  <img src="reports/figures/cover.svg" alt="Đài quan sát app học ngoại ngữ: AI đọc 623.000 bình luận tiếng Việt để biết người học khen gì, chê gì, và từ khi nào" width="100%">
</picture>
</h1>

Tiếng Việt · [English](README.en.md)

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-ViSoBERT-EE4C2C?logo=pytorch&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-TF--IDF-F7931E?logo=scikitlearn&logoColor=white)
![Web](https://img.shields.io/badge/Web-GitHub%20Pages-222?logo=github&logoColor=white)

### [Chấm thử một bình luận](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/) · [Đài quan sát](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/dai-quan-sat.html) · [Học bạ](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/hoc-ba.html) · [Đố vui](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/do-vui.html)

[Phát hiện](#phát-hiện-chính) · [Kết quả mô hình](#kết-quả-mô-hình) · [Cách hoạt động](#cách-hoạt-động) · [Dữ liệu](#dữ-liệu) · [Cài đặt](#cài-đặt) · [Hạn chế](#hạn-chế)

</div>

Số sao trên Google Play không cho biết người dùng đang nói về **bài học**, **ứng dụng** hay **giá tiền**. Dự án này huấn luyện mô hình đọc bình luận tiếng Việt, kể cả teencode và emoji, rồi dùng nó để theo dõi 20 app học ngoại ngữ từ 2019 đến 2026.

<table>
<tr>
<td width="50%" valign="top">
<a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/"><img src="assets/demo-score.gif" width="100%" alt="Gõ một bình luận, ba điểm được viết ra, rồi gạch bớt từ để điểm thay đổi"></a>
<b><a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/">Chấm điểm</a></b><br>Gõ một câu hoặc mở tệp CSV. Bút đỏ gạch chân từ kéo điểm xuống, bấm vào một từ để gạch bỏ và xem điểm đổi ra sao.
</td>
<td width="50%" valign="top">
<a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/dai-quan-sat.html"><img src="assets/time-machine.gif" width="100%" alt="Hai mươi vòng tròn chuyển động từ 2019 đến 2026, trôi dần lên góc phải"></a>
<b><a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/dai-quan-sat.html">Đài quan sát</a></b><br>Cỗ máy thời gian của 20 app: càng sang phải càng nhiều người nhắc tới tiền, càng lên cao càng nhiều đánh giá 1–2 sao.
</td>
</tr>
<tr>
<td width="50%" valign="top">
<a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/hoc-ba.html"><img src="assets/demo-report-card.gif" width="100%" alt="Lật học bạ của Duolingo, Cake và HelloTalk"></a>
<b><a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/hoc-ba.html">Học bạ</a></b><br>Điểm ba môn của từng app qua tám năm, xếp loại, lời phê, tải về thành ảnh.
</td>
<td width="50%" valign="top">
<a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/do-vui.html"><img src="assets/demo-quiz.gif" width="100%" alt="Đoán số sao của một bình luận rồi so với AI"></a>
<b><a href="https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/do-vui.html">Đố vui</a></b><br>Đọc bình luận thật, đoán người viết cho mấy sao và thi với AI.
</td>
</tr>
</table>

**Chạy tại chỗ:** mô hình 0,9 MB chạy ngay trong trình duyệt, không cần máy chủ, không gửi bình luận đi đâu, mất mạng vẫn dùng được.

Ví dụ mô hình chấm:

| Bình luận | Bài học | Ứng dụng | Chi phí |
|---|:-:|:-:|:-:|
| *Bài học hay nhưng gói pro đắt quá* | 4 | 3 | 2 |
| *app lag, ko vào đc* | – | 1 | – |
| *hoc rat vui, de hieu nhung quang cao nhieu qua* | 4 | 3 | 2 |

<details>
<summary><b>Ảnh chụp rõ nét từng trang</b></summary>

<img src="assets/web-demo.png" width="860" alt="Trang chấm điểm: ba điểm viết tay, lời phê bút đỏ và các từ được gạch chân">

<img src="assets/report-card-demo.png" width="860" alt="Học bạ của Duolingo với điểm ba môn từ 2019 đến 2026">

<img src="assets/quiz-demo.png" width="860" alt="Một câu đố: người viết, người chơi và AI cho mấy sao">

<img src="assets/observatory-demo.png" width="860" alt="Đài quan sát với sổ điểm 20 ứng dụng theo quý">

</details>

## Phát hiện chính

**1. Phải trả tiền và lỗi là hai lý do bị chê nhiều nhất.** Trong 20 app, chuyện trả tiền đứng đầu ở 9 app, lỗi và lag đứng đầu ở 8 app.

![Mỗi app bị chê vì chuyện gì](reports/figures/complaint_topics.png)

**2. Người dùng nói về tiền nhiều hơn và khó tính hơn.** Trung bình của 14 app có mặt từ năm 2019, tỷ lệ bình luận nhắc tới chi phí tăng từ 5% lên 15%, tỷ lệ cho 1–2 sao tăng từ 5% lên 17%. Trong học bạ, 13/20 app bị hạ một bậc xếp loại chỉ vì môn Chi phí.

![Điểm ba môn của 20 app](reports/figures/report_cards.png)

**3. Một bản cập nhật có thể làm mất lòng người dùng chỉ trong một tháng.** Tháng 8/2022, tỷ lệ 1–2 sao của Quizlet nhảy từ 4% lên 72%, kèm hàng loạt yêu cầu trả lại bản cũ. Tháng 10/2025, Duolingo đổi trái tim thành năng lượng, và 39% đánh giá thấp trong tháng nhắc tới chuyện này.

![Mười lăm đợt người dùng nổi giận](reports/figures/event_timeline.png)

<details>
<summary><b>Nhìn gần đợt của Quizlet</b></summary>

![Quizlet tháng 8/2022](reports/figures/event_quizlet.png)

</details>

**4. Chỉ nhìn số sao sẽ bỏ sót khoảng 3/10 lời chê.** Nhiều người vẫn cho 4–5 sao rồi mới viết điều họ không hài lòng.

![Lời chê theo số sao](reports/figures/hidden_complaints.png)

**5. Không phải đợt chê nào cũng do app tệ đi.** Ngày 11/4/2022, Duolingo nhận 252 đánh giá 1–2 sao, trong đó nhiều người đùa theo trào lưu chú cú đe dọa ai bỏ học. LingoDeer cũng từng nhận 65 đánh giá thấp trong một ngày, một số người nhắc tới một video TikTok.

<details>
<summary><b>Toàn cảnh 20 app theo quý</b></summary>

![Sổ điểm 20 app](reports/figures/observatory_heatmap.png)

</details>

## Kết quả mô hình

Đo trên 5.658 bình luận với 3.731 nội dung khác nhau, **không nội dung nào xuất hiện khi huấn luyện**. Mỗi nội dung chỉ được tính một lần, dù nó lặp lại bao nhiêu lần trong dữ liệu.

| Mô hình | F1, 3 mức | Đúng 3 mức | Đúng 5 mức | Lệch tối đa 1 điểm |
|---|:-:|:-:|:-:|:-:|
| **Bản chưng cất (chạy trên web)** | **72,8** (71,4–74,2) | **80,9** | **64,2** (62,9–65,5) | **90,3** |
| ViSoBERT | 71,8 (70,3–73,1) | 79,6 | 63,2 (61,8–64,5) | 89,9 |
| Logistic Regression | 70,5 (69,1–71,8) | 79,1 | 61,6 (60,3–62,9) | 89,2 |
| Bi-GRU | 69,4 (67,9–70,8) | 78,3 | 60,2 (59,0–61,5) | 88,1 |
| TextCNN | 68,8 (67,2–70,2) | 77,6 | 59,2 (57,9–60,5) | 88,0 |
| Bi-LSTM | 68,8 (67,3–70,3) | 78,5 | 59,9 (58,7–61,3) | 88,2 |
| Linear SVM | 67,7 (66,2–69,0) | 76,2 | 59,4 (58,1–60,7) | 86,8 |
| *Luôn đoán lớp đông nhất* | 43,0 (42,0–44,1) | 72,2 | 47,5 (46,1–48,9) | 72,6 |

<sub>"3 mức" gộp điểm thành tệ (1–2), bình thường (3) và tốt (4–5). Trong ngoặc là khoảng tin cậy 95%, bootstrap theo nội dung bình luận.</sub>

**Mô hình nhỏ trên web đạt kết quả ngang ViSoBERT**, dù nhẹ hơn khoảng 400 lần. Nó học lại từ điểm mà ViSoBERT chấm cho 341.975 bình luận chưa có nhãn (chưng cất tri thức). So trên cùng các câu, F1 chênh +1,1 điểm (khoảng tin cậy 95%: +0,0 đến +2,2), tức là gần như ngang nhau.

**Kiểm chứng độc lập:** trên khoảng 325.000 bình luận mới, điểm của mô hình web phân biệt đánh giá 4–5 sao với 1–2 sao có AUC **0,938**, của ViSoBERT là **0,934**. Số sao không hề được dùng khi huấn luyện.

![So sánh các mô hình](reports/figures/model_comparison.png)

### Mô hình sai ở đâu

![Câu nào dễ bị chấm sai và mức chắc chắn](reports/figures/reliability.png)

- **Khi sai thì thường sai ít.** 73% số lần sai chỉ lệch đúng một điểm. Chỉ 2,8% số điểm bị lật hẳn giữa tệ và tốt.
- **Câu vừa khen vừa chê khó nhất.** Có "nhưng", "tuy" thì tỷ lệ đúng 3 mức giảm từ 82% xuống 70%.
- **Gõ không dấu vẫn chấm được.** Trước khi học thêm câu bỏ dấu, độ chính xác 5 mức trên bản bỏ dấu của tập kiểm tra chỉ là 49,8%. Bây giờ là 63,6%, còn câu gốc là 64,3%.
- **Mức chắc chắn đáng tin.** Mô hình nói chắc bao nhiêu thì đúng gần bấy nhiêu, lệch trung bình 1,7 điểm phần trăm.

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
  <img src="reports/figures/system-overview.svg" alt="Bình luận đã gán nhãn dạy ViSoBERT. ViSoBERT chấm 623.000 bình luận mới, kết quả dùng để dạy mô hình nhỏ chạy trên web và để tổng hợp thành đài quan sát" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="reports/figures/review-scorer-pipeline-dark.svg">
  <img src="reports/figures/review-scorer-pipeline.svg" alt="Một bình luận đi qua năm bước: gõ, chuẩn hóa, tách cụm, 24 nơron, ra điểm cho bài học, ứng dụng và chi phí" width="100%">
</picture>

Cả hai hình đều vẽ từ số liệu thật: số bình luận từng tháng, màu của từng app, độ chú ý giữa các từ trong ViSoBERT, nơron và xác suất của đúng câu ví dụ. Hình được tạo bằng [`scripts/make_diagrams.py`](scripts/make_diagrams.py), chạy lại là có hình mới theo dữ liệu mới.

- **Chia tập theo nội dung.** Mọi bình luận giống nhau sau chuẩn hóa nằm chung một tập (70% huấn luyện, 10% validation, 20% kiểm tra, tính theo số nội dung).
- **Giữ lại chữ "hay".** Bản đầu coi "hay" là stopword và xóa nó, trong khi đây là từ khen phổ biến nhất, có trong 5.618 bình luận.
- **Phát hiện đợt chê bằng thống kê.** Mỗi tháng được so với sáu tháng trước bằng kiểm định hai tỷ lệ, chỉ ghi nhận khi z > 4, tăng ít nhất 5 điểm phần trăm và gấp rưỡi.
- **Chủ đề được đo, không chỉ đoán.** Đọc 165 cặp câu và chủ đề chọn ngẫu nhiên, 89% được xếp đúng. Bộ luật đầu tiên chỉ đúng khoảng 78%.
- **Python và web cho cùng kết quả.** Kiểm thử tự động đối chiếu điểm của hai phía trên 60 câu và chủ đề trên hơn 700 câu.
- **Lời phê không do AI sinh văn bản viết.** Câu chữ được ghép theo mẫu từ điểm số và chủ đề, nên luôn khớp với số liệu.

Chi tiết: [thẻ mô hình](reports/MODEL_CARD.md) và [thẻ dữ liệu](reports/DATA_CARD.md).

## Dữ liệu

| Bộ | Số bình luận | Ứng dụng | Nhãn | Trong repo |
|---|--:|:-:|---|---|
| Đã gán nhãn | 30.000 | 5 | điểm ba khía cạnh | có |
| Đài quan sát | 622.691 | 20 | số sao, điểm do mô hình chấm | chỉ số liệu tổng hợp |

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

Xem web trên máy: mở `docs/index.html` bằng trình duyệt.

### Chạy lại từ đầu

```bash
pip install -e ".[train,observatory,dev]"

# 1. Thí nghiệm trên dữ liệu đã gán nhãn
python scripts/run_experiments.py                              # khoảng 5 phút trên CPU
python scripts/train_transformer.py --checkpoint visobert.pt   # nên có GPU

# 2. Đài quan sát
python scripts/crawl_reviews.py                                # khoảng 30 phút
python scripts/score_reviews.py --weights visobert.pt.best     # khoảng 45 phút trên CPU
python scripts/build_observatory.py

# 3. Mô hình web, số liệu và biểu đồ
python scripts/distill.py
python scripts/export_web.py --model-only                      # nén trọng số cho web
python scripts/analyze_errors.py
python scripts/export_web.py
python scripts/build_quiz.py                                   # bộ câu đố đoán số sao
python scripts/make_figures.py
python scripts/make_diagrams.py                                # bìa và sơ đồ SVG có chuyển động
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
- **Mô hình nhầm với câu đùa và lời khen nói ngược.** Đọc 80 câu bị đánh dấu là chê trong nhóm 4–5 sao thì 68 câu đúng là phàn nàn.
- **Học bạ và xếp loại chỉ là cách trình bày.** Người ta thường nhắc tới tiền khi đang bực, nên môn Chi phí thấp ở mọi app. Hãy so các app với nhau, đừng đọc con số riêng lẻ.
- **Người viết bình luận không đại diện cho mọi người dùng**, và Google Play có thể đã gỡ bớt bình luận cũ.
- **Duolingo chiếm 64% số bình luận**, nên các con số gộp nghiêng về app này. So sánh giữa các app luôn dùng tỷ lệ trong từng app.
- **Chủ đề bắt bằng từ khóa** nên có câu bị bỏ sót hoặc xếp nhầm. 55% lời chê không thuộc chủ đề nào, gồm câu chê chung như "tệ quá" và những chuyện luật chưa bắt được, ví dụ xếp hạng hay môn cờ vua.
- **Phần đọc kiểm tra do trợ lý AI thực hiện**, chưa có người thứ hai đối chiếu.

## Nhóm thực hiện

Nguyễn Lê Nguyên Khánh, Huỳnh Quốc Anh, Trần Quang Hưng. Lớp DHKHMT19A, Khoa Công nghệ Thông tin, Trường Đại học Công nghiệp TP.HCM.

Giảng viên hướng dẫn: TS. Đặng Thị Phúc. Môn Học sâu.

## Tham khảo

- Nguyen và cộng sự (2023). *ViSoBERT: A Pre-Trained Language Model for Vietnamese Social Media Text Processing.* EMNLP 2023. [Mô hình](https://huggingface.co/uitnlp/visobert)
- Nguyen, D. Q., & Nguyen, A. T. (2020). *PhoBERT: Pre-trained language models for Vietnamese.* Findings of EMNLP 2020.
- Hinton, G., Vinyals, O., & Dean, J. (2015). *Distilling the Knowledge in a Neural Network.* arXiv:1503.02531.
- Phông chữ [Lexend](https://www.lexend.com/) và [Patrick Hand](https://fonts.google.com/specimen/Patrick+Hand), giấy phép SIL Open Font License 1.1.

Dự án phục vụ học tập, không liên kết với các ứng dụng được nhắc tới. Nội dung bình luận thuộc về người dùng đã đăng trên Google Play.
