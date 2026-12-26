<div align="center">

<h1>Phân tích cảm xúc theo khía cạnh<br>từ đánh giá ứng dụng học ngoại ngữ</h1>

Mô hình học sâu chấm riêng bài học, ứng dụng và chi phí trên 622.691 bình luận Google Play tiếng Việt

Tiếng Việt · [English](README.en.md)

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-ViSoBERT-EE4C2C?logo=pytorch&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-TF--IDF-F7931E?logo=scikitlearn&logoColor=white)
![Web](https://img.shields.io/badge/Web-GitHub%20Pages-222?logo=github&logoColor=white)
[![Giấy phép MIT](https://img.shields.io/badge/Gi%E1%BA%A5y%20ph%C3%A9p-MIT-0b63ce)](LICENSE)

### [Chấm thử một bình luận](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/) · [Đài quan sát](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/dai-quan-sat.html) · [Học bạ](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/hoc-ba.html) · [Đố vui](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/do-vui.html)

</div>

Số sao trên Google Play không cho biết người dùng đang nói về **bài học**, **ứng dụng** hay **giá tiền**. Dự án này huấn luyện mô hình đọc bình luận tiếng Việt, kể cả teencode và emoji, rồi dùng nó để theo dõi 20 app học ngoại ngữ từ 2019 đến 2026. Đây là bài toán phân tích cảm xúc theo khía cạnh [[1]](#tham-khảo), từng được nghiên cứu cho tiếng Việt trên bình luận về điện thoại [[2]](#tham-khảo).

<table>
<tr>
<td align="center" width="20%"><h3>622.691</h3>bình luận đã đọc</td>
<td align="center" width="20%"><h3>20 app</h3>trong 8 năm</td>
<td align="center" width="20%"><h3>83.016</h3>lời chê được phân loại</td>
<td align="center" width="20%"><h3>0,9 MB</h3>mô hình chạy trên web</td>
<td align="center" width="20%"><h3>0,938</h3>AUC khi kiểm bằng số sao thật</td>
</tr>
</table>

**Mục lục**

1. [Bốn trang web](#bốn-trang-web)
2. [Phát hiện chính](#phát-hiện-chính): [bảng 20 app](#bảng-tổng-hợp-20-app), [11 chủ đề bị chê](#mười-một-chủ-đề-bị-chê), [15 đợt nổi giận](#mười-lăm-đợt-người-dùng-nổi-giận)
3. [Cách hoạt động](#cách-hoạt-động)
4. [Dữ liệu](#dữ-liệu)
5. [Kết quả mô hình](#kết-quả-mô-hình): [sai ở đâu](#mô-hình-sai-ở-đâu), [các thử nghiệm](#các-thử-nghiệm), [so với báo cáo đầu tiên](#vì-sao-điểm-thấp-hơn-báo-cáo-đầu-tiên)
6. [Cài đặt](#cài-đặt) và [chạy lại từ đầu](#chạy-lại-từ-đầu)
7. [Cấu trúc](#cấu-trúc) và [hạn chế](#hạn-chế)
8. [Tham khảo](#tham-khảo)
9. [Nhóm thực hiện](#nhóm-thực-hiện) và [giấy phép](#giấy-phép)

## Bốn trang web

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

Mô hình chạy ngay trong trình duyệt, không cần máy chủ, không gửi bình luận đi đâu, mất mạng vẫn dùng được. Trang tự đổi sang giao diện bảng phấn khi máy bật chế độ tối.

### Trang chấm điểm

[<img src="assets/web-demo.png" width="100%" alt="Trang chấm điểm: ba điểm viết tay, lời phê bút đỏ và các từ được gạch chân">](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/)

- Ba điểm từ 1 đến 5 cho bài học, ứng dụng, chi phí. Dấu "–" là câu không nhắc tới, dấu "?" là có thể nhắc tới nhưng mô hình chưa chắc.
- Gạch chân xanh là từ kéo điểm lên, gạch lượn đỏ là từ kéo điểm xuống. Bấm vào một từ để gạch bỏ và xem điểm đổi ra sao.
- Lời phê ghép từ điểm số và chủ đề bị chê, kèm so sánh với các app khác.
- Chấm cả danh sách hoặc tệp CSV, rồi tải kết quả về.

Ví dụ mô hình chấm thật:

| Bình luận | Bài học | Ứng dụng | Chi phí |
|---|:-:|:-:|:-:|
| *Bài học hay nhưng gói pro đắt quá* | 4 | 3 | 2 |
| *app lag, ko vào đc* | – | 1 | – |
| *hoc rat vui, de hieu nhung quang cao nhieu qua* | 4 | 3 | 2 |
| *App xịn, học miễn phí mà bài nào cũng dễ hiểu 😍* | 5 | 5 | 5 |
| *Từ ngày cập nhật cứ vào là văng, bực thật* | – | 1 | – |
| *Bắt trả tiền mới cho học tiếp, chán* | – | – | 1 |
| *tạm được, thỉnh thoảng hơi lag* | 3 | 2 | – |

### Đài quan sát

[<img src="assets/observatory-demo.png" width="100%" alt="Đài quan sát với sổ điểm 20 ứng dụng theo quý">](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/dai-quan-sat.html)

- Sổ điểm 20 app theo từng quý, ô càng đỏ thì càng nhiều người cho 1–2 sao. Chấm đen là đợt chê bất thường.
- Cỗ máy thời gian: bấm phát để xem 20 app trôi đi từ 2019 đến 2026.
- Mỗi app có biểu đồ theo tháng, 11 chủ đề bị chê và trích nguyên văn bình luận. Có thể so hai app và tải số liệu CSV.

### Học bạ

[<img src="assets/report-card-demo.png" width="100%" alt="Học bạ của Duolingo với điểm ba môn từ 2019 đến 2026">](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/hoc-ba.html)

- Điểm ba môn của từng app qua tám năm trên thang 10, xếp loại và thứ hạng trong 20 app.
- Lời phê tự động nêu môn mạnh, môn yếu, môn tăng giảm nhiều nhất qua các năm và chuyện bị nhắc nhiều nhất.
- Tải học bạ về thành ảnh hoặc chép liên kết để gửi cho người khác.

### Đố vui

[<img src="assets/quiz-demo.png" width="100%" alt="Một câu đố: người viết, người chơi và AI cho mấy sao">](https://khanhnlenguyen.github.io/vietnamese-absa-language-apps/do-vui.html)

- Mười bình luận thật mỗi ngày. Đoán người viết cho mấy sao, trúng được 2 điểm, lệch một sao được 1 điểm.
- AI cũng chỉ thấy đúng câu đó. Trung bình nó được khoảng 14 trên 20 điểm.

## Phát hiện chính

**1. Phải trả tiền và lỗi là hai lý do bị chê nhiều nhất.** Trong 20 app, chuyện trả tiền đứng đầu ở 9 app, lỗi và lag đứng đầu ở 8 app. Số trong ô là phần trăm lời chê của app đó có nhắc tới chủ đề.

![Mỗi app bị chê vì chuyện gì](reports/figures/complaint_topics.png)

**2. Người ta bớt chê lỗi, chuyển sang chê tiền.** Ở 11 app năm nào cũng có đủ lời chê để so, tỷ lệ lời chê nhắc chuyện phải trả tiền tăng từ 14% lên 28%, trong khi chuyện lỗi giảm từ 18% xuống 11%. Chiều này đúng ở 10/11 app với chuyện trả tiền và 8/11 app với chuyện lỗi.

![Sáu chủ đề bị chê nhiều nhất từ 2019 đến 2026](reports/figures/topic_trends.png)

Đủ 11 chủ đề theo từng năm:

<p align="center"><img src="reports/figures/topic_by_year.png" width="640" alt="Tỷ lệ lời chê theo chủ đề và năm"></p>

**3. Người dùng nói về tiền nhiều hơn và khó tính hơn.** Trung bình của 14 app có mặt từ năm 2019, tỷ lệ bình luận nhắc tới chi phí tăng từ 5% lên 15%, tỷ lệ cho 1–2 sao tăng từ 5% lên 17%. Vùng mờ là khoảng tin cậy 95%, càng rộng thì các app càng khác nhau.

![Tỷ lệ nhắc tới chi phí, tỷ lệ 1–2 sao và điểm môn Chi phí theo năm](reports/figures/yearly_trends.png)

**4. Chi phí kéo cả lớp xuống.** Trong học bạ, 15 trên 20 app dưới 5 điểm môn này, và 13 app bị hạ một bậc xếp loại chỉ vì nó. Không app nào có môn Chi phí cao hơn hai môn còn lại.

![Điểm ba môn của 20 app](reports/figures/report_cards.png)

**5. Một bản cập nhật có thể làm mất lòng người dùng chỉ trong một tháng.** Tháng 8/2022, tỷ lệ 1–2 sao của Quizlet nhảy từ 4% lên 72%, kèm hàng loạt yêu cầu trả lại bản cũ.

![Quizlet tháng 8/2022](reports/figures/event_quizlet.png)

**6. Chỉ nhìn số sao sẽ bỏ sót khoảng 3/10 lời chê.** Nhiều người vẫn cho 4–5 sao rồi mới viết điều họ không hài lòng. Biểu đồ dưới là tỷ lệ bình luận có lời chê ở từng mức sao.

<p align="center"><img src="reports/figures/hidden_complaints.png" width="600" alt="Tỷ lệ bình luận có lời chê theo số sao"></p>

**7. Không phải đợt chê nào cũng do app tệ đi.** Ngày 11/4/2022, Duolingo nhận 252 đánh giá 1–2 sao, trong đó nhiều người đùa theo trào lưu chú cú đe dọa ai bỏ học. LingoDeer cũng từng nhận 65 đánh giá thấp trong một ngày, một số người nhắc tới một video TikTok.

### Bảng tổng hợp 20 app

Điểm ba môn theo thang 10, do mô hình chấm từ bình luận. Xếp theo điểm trung bình. Người ta thường chỉ nhắc tới tiền khi đang bực, nên môn Chi phí thấp ở mọi app: hãy so các app với nhau, đừng đọc con số riêng lẻ.

| App | Bình luận | 1–2 sao | Bài học | Ứng dụng | Chi phí | Trung bình | Xếp loại | Bị chê nhiều nhất |
|---|--:|--:|:-:|:-:|:-:|:-:|---|---|
| Cake | 46.801 | 4% | 8,7 | 8,3 | 5,5 | **7,5** | Khá | Lỗi, văng, lag (20%) |
| HeyJapan | 6.167 | 3% | 8,7 | 8,1 | 5,3 | **7,4** | Khá | Lỗi, văng, lag (22%) |
| Memrise | 8.277 | 4% | 8,6 | 8,2 | 5,1 | **7,3** | Khá | Lỗi, văng, lag (21%) |
| HelloChinese | 25.015 | 2% | 8,7 | 8,2 | 4,8 | **7,2** | Trung bình | Phải trả tiền (43%) |
| Simpler | 14.219 | 3% | 8,6 | 8,2 | 4,8 | **7,2** | Trung bình | Phải trả tiền (41%) |
| SuperChinese | 11.146 | 4% | 8,7 | 7,9 | 5,0 | **7,2** | Khá | Phải trả tiền (28%) |
| The Coach | 4.827 | 11% | 8,7 | 7,9 | 5,0 | **7,2** | Khá | Lỗi, văng, lag (21%) |
| Speak | 5.763 | 5% | 8,7 | 8,2 | 4,3 | **7,1** | Trung bình | Phải trả tiền (36%) |
| LingoDeer | 14.561 | 7% | 8,7 | 8,1 | 4,2 | **7,0** | Trung bình | Phải trả tiền (42%) |
| Quizlet | 10.444 | 10% | 8,5 | 7,9 | 4,6 | **7,0** | Trung bình | Phải trả tiền (23%) |
| ELSA Speak | 25.342 | 8% | 8,6 | 8,0 | 4,3 | **7,0** | Trung bình | Lỗi, văng, lag (20%) |
| Busuu | 1.621 | 7% | 8,4 | 7,8 | 4,5 | **6,9** | Trung bình | Quảng cáo (19%) |
| Duolingo | 400.798 | 10% | 8,4 | 7,6 | 4,5 | **6,8** | Trung bình | Lỗi, văng, lag (13%) |
| MochiVocab | 4.629 | 12% | 8,4 | 7,5 | 4,6 | **6,8** | Trung bình | Phải trả tiền (29%) |
| Mondly | 7.182 | 7% | 8,4 | 7,9 | 4,0 | **6,8** | Trung bình | Phải trả tiền (28%) |
| EWA | 3.731 | 9% | 8,4 | 7,9 | 3,8 | **6,7** | Trung bình | Phải trả tiền (29%) |
| Babilala | 16.494 | 14% | 8,3 | 7,5 | 3,9 | **6,6** | Trung bình | Lỗi, văng, lag (10%) |
| Mazii | 8.176 | 8% | 8,1 | 7,6 | 3,8 | **6,5** | Trung bình | Quảng cáo (34%) |
| Monkey Junior | 6.010 | 20% | 8,1 | 7,2 | 3,5 | **6,3** | Trung bình | Lỗi, văng, lag (24%) |
| HelloTalk | 1.488 | 33% | 7,4 | 5,8 | 3,8 | **5,7** | Trung bình | Tài khoản, mất tiến độ (16%) |

Toàn cảnh theo quý. Ô trắng là quý có dưới 20 bình luận:

![Sổ điểm 20 app](reports/figures/observatory_heatmap.png)

### Mười một chủ đề bị chê

83.016 bình luận có ít nhất một khía cạnh bị chấm 1–2 điểm. Một lời chê có thể thuộc nhiều chủ đề. Câu ví dụ trích nguyên văn từ Google Play, là ý kiến cá nhân và chưa được kiểm chứng.

| Chủ đề | Số lời chê | Ví dụ |
|---|--:|---|
| **Lỗi, văng, lag** | 11.534 | “Cực kỳ lag, cảm giác rất khó chịu” (Speak, 8/2024) |
| **Quảng cáo** | 8.285 | “Không còn tốt như ngày xưa, quá nhiều quảng cáo.” (Cake, 5/2024) |
| **Phải trả tiền** | 7.928 | “Học thôi cũng phải mua gói đăng kí” (Quizlet, 2/2025) |
| **Giới hạn lượt học** | 5.313 | “Cập nhật xong chán hẳn, học có 5 lượt thì thuộc được gì?” (Quizlet, 8/2022) |
| **Bản cập nhật** | 2.514 | “Phiên bản mới không hay bằng phiên bản cũ 😡😡🤬🤬” (Duolingo, 6/2023) |
| **Tài khoản, mất tiến độ** | 2.510 | “Tự đăng xuất rồi mất hết học phần đã soạn của tôi” (Quizlet, 1/2025) |
| **Nội dung, chấm sai** | 2.411 | “Bài học bản dịch sai tương đối nhiều” (Cake, 8/2024) |
| **Nhận giọng nói** | 2.135 | “Nói rõ to và đúng mà nó vẫn cho sai” (Mondly, 7/2023) |
| **Trừ tiền, hoàn tiền** | 1.825 | “Tự gia hạn mà không thông báo trước cho khách hàng” (Memrise, 3/2022) |
| **Nhắc học quá nhiều** | 933 | “Xóa game rồi nhưng vẫn nhận đc thông báo 🤨” (Duolingo, 4/2022) |
| **Chăm sóc khách hàng** | 750 | “Đã liên hệ qua email nhưng chưa thấy phản hồi lại” (Busuu, 8/2024) |

### Mười lăm đợt người dùng nổi giận

Đợt chê được phát hiện tự động: tỷ lệ 1–2 sao của một tháng cao hẳn so với sáu tháng trước đó.

![Mười lăm đợt người dùng nổi giận](reports/figures/event_timeline.png)

| Tháng | App | 1–2 sao | Đánh giá thấp | Chuyện gì xảy ra |
|---|---|:-:|--:|---|
| 7/2019 | ELSA Speak | 6% → **24%** | 32 | Chưa rõ sự kiện. Nhiều nhất là lỗi, văng, lag (8 lời chê) |
| 8/2019 | LingoDeer | 3% → **8%** | 34 | Chưa rõ sự kiện. Nhiều nhất là phải trả tiền (14 lời chê) |
| 3/2020 | LingoDeer | 10% → **22%** | 37 | Chưa rõ sự kiện. Nhiều nhất là phải trả tiền (23 lời chê) |
| 4/2021 | LingoDeer | 7% → **34%** | 82 | 65 đánh giá thấp trong một ngày, một số người nhắc tới một video TikTok |
| 6/2021 | ELSA Speak | 6% → **16%** | 37 | Chưa rõ sự kiện. Nhiều nhất là lỗi, văng, lag (9 lời chê) |
| 6/2021 | Mazii | 9% → **24%** | 20 | Chưa rõ sự kiện. Nhiều nhất là quảng cáo (14 lời chê) |
| 8/2021 | Cake | 2% → **12%** | 170 | Ra gói trả phí Cake Plus, trước đó gần như miễn phí hoàn toàn |
| 10/2021 | Monkey Junior | 21% → **41%** | 47 | Phiên bản 3.0 tải lâu, hay lỗi |
| 4/2022 | Duolingo | 8% → **16%** | 817 | Trào lưu đùa về chú cú đe dọa ai bỏ học, riêng ngày 11/4 có 252 đánh giá thấp |
| 8/2022 | Quizlet | 4% → **72%** | 200 | Theo người dùng, bản cập nhật chuyển nhiều chế độ học quen thuộc sang trả phí |
| 8/2022 | Babilala | 13% → **25%** | 58 | Chưa rõ sự kiện. Nhiều nhất là lỗi, văng, lag (4 lời chê) |
| 11/2022 | Duolingo | 14% → **22%** | 835 | Giao diện mới, nhiều quảng cáo hơn, không còn tim vô hạn |
| 10/2023 | ELSA Speak | 14% → **37%** | 31 | Chưa rõ sự kiện. Nhiều nhất là phải trả tiền (6 lời chê) |
| 10/2025 | Duolingo | 11% → **19%** | 1.217 | Trái tim đổi thành năng lượng, trả lời đúng cũng bị trừ. 39% đánh giá thấp nhắc tới chuyện này |
| 1/2026 | Speak | 5% → **12%** | 26 | Chưa rõ sự kiện. Nhiều nhất là phải trả tiền (9 lời chê) |

## Cách hoạt động

ViSoBERT [[3]](#tham-khảo) là mô hình ngôn ngữ lớn, hiểu tốt tiếng Việt trên mạng xã hội nhưng nặng gần 400 MB nên không chạy được trên trang web. Vì vậy nó đóng vai **thầy**: học từ câu đã gán nhãn, chấm thật nhiều câu mới, rồi dạy lại cho một mô hình **trò** đủ nhẹ [[4]](#tham-khảo).

![Câu có nhãn dạy ViSoBERT. ViSoBERT chấm 623.000 bình luận mới và dạy mô hình trò chạy trên web. Các bình luận đã chấm được tổng hợp thành đài quan sát và học bạ](reports/figures/system-overview.png)

| Chặng | Đầu vào | Đầu ra | Thời gian đã chạy |
|---|---|---|--:|
| 1. Dạy thầy | 20.342 câu có nhãn | ViSoBERT đã tinh chỉnh, 97,6 triệu tham số | khoảng 34 phút |
| 2. Thu thập | 20 app trên Google Play | 622.691 bình luận từ 2019 | khoảng 30 phút |
| 3. Thầy chấm | 374.835 câu khác nhau | xác suất cho ba khía cạnh | khoảng 45 phút |
| 4. Dạy trò | câu có nhãn và 341.975 câu thầy đã chấm | mô hình 480.474 tham số, nén còn 0,9 MB | khoảng 3 phút |
| 5. Tổng hợp | điểm, số sao, ngày viết | xu hướng, chủ đề, đợt chê, học bạ | vài phút |

Khi bạn gõ một câu, mô hình trò xử lý như sau:

![Một bình luận đi qua bốn bước: chuẩn hóa, TF-IDF, lớp ẩn 24 nơron và softmax](reports/figures/review-scorer-pipeline.png)

<sub>Khung cam là điểm được chọn: Bài học 4, Chi phí 2, còn Ứng dụng không được nhắc tới.</sub>

Bước chuẩn hóa giúp mô hình đọc được cách viết trên mạng:

| Người dùng viết | Mô hình đọc thành | Loại |
|---|---|---|
| app ko vào đc | app không vào được | viết tắt |
| mn nên thử, qc hơi nhìu | mọi người nên thử quảng cáo hơi nhìu | teencode |
| Hayyyy lắm luônnnn | hay lắm luôn | kéo dài chữ |
| Dễ hiểu lắm :)) | dễ hiểu lắm [cười] | mặt cười gõ bằng dấu |
| hoc rat vui | học rất vui | không dấu, mô hình được học thêm từ câu bỏ dấu |

Những điểm đáng chú ý trong cách làm:

- **Chia tập theo nội dung.** Mọi bình luận giống nhau sau chuẩn hóa nằm chung một tập, nên không câu nào vừa được học vừa được đem ra kiểm tra.
- **Giữ lại chữ "hay".** Bản đầu coi "hay" là từ thừa và xóa nó, trong khi đây là từ khen phổ biến nhất, có trong 5.618 bình luận.
- **Phát hiện đợt chê bằng thống kê.** Mỗi tháng được so với sáu tháng trước bằng kiểm định hai tỷ lệ, chỉ ghi nhận khi z > 4, tăng ít nhất 5 điểm phần trăm và gấp rưỡi.
- **Chủ đề được đo, không chỉ đoán.** Đọc 165 cặp câu và chủ đề chọn ngẫu nhiên, 89% được xếp đúng. Bộ luật đầu tiên chỉ đúng khoảng 78%.
- **Python và web cho cùng kết quả.** Kiểm thử tự động đối chiếu điểm của hai phía trên 60 câu và chủ đề trên hơn 700 câu.

## Dữ liệu

| Bộ | Số bình luận | Ứng dụng | Nhãn | Trong repo |
|---|--:|:-:|---|---|
| Đã gán nhãn | 30.000 | 5 | điểm ba khía cạnh | có |
| Đài quan sát | 622.691 | 20 | số sao, điểm do mô hình chấm | chỉ số liệu tổng hợp |

### Bộ đài quan sát

Thu thập ngày 23/12/2026. Nửa sau của giai đoạn này chủ yếu là bình luận về Duolingo, nên mọi so sánh đều tính tỷ lệ trong từng app trước rồi mới lấy trung bình.

![Số bình luận theo quý, tách Duolingo và 19 app còn lại](reports/figures/review_volume.png)

### Bộ đã gán nhãn

Mỗi bình luận có ba nhãn: `1` rất tệ, `2` tệ, `3` bình thường, `4` tốt, `5` rất tốt, `-1` không nhắc tới (đổi thành `0` khi huấn luyện).

![Đọc dữ liệu trong notebook](assets/notebook-data.png)

![Phân bố nhãn](reports/figures/label_distribution.png)

Phần lớn bình luận rất ngắn, một nửa có tối đa 4 từ:

<p align="center"><img src="reports/figures/text_length.png" width="640" alt="Phân bố độ dài bình luận"></p>

Cảm xúc của từng app:

![Cảm xúc theo ứng dụng](reports/figures/app_sentiment.png)

Từ hay gặp trong câu khen và câu chê, sau khi bỏ từ đệm:

![Đám mây từ của câu khen và câu chê](reports/figures/wordcloud.png)

Những cụm hai từ xuất hiện khi chê nhiều hơn khi khen, và ngược lại. Trục ngang là tỷ lệ câu trong nhóm có chứa cụm đó:

![Cụm từ hay gặp khi chê và khi khen ở từng khía cạnh](reports/figures/keywords.png)

Cách chia để huấn luyện và kiểm tra:

| Tập | Số bình luận | Nội dung khác nhau | Dùng để |
|---|--:|--:|---|
| Huấn luyện | 20.342 | 13.056 | dạy mô hình |
| Validation | 3.996 | 1.866 | chọn cấu hình, dừng sớm |
| Kiểm tra | 5.658 | 3.731 | đo điểm cuối cùng |

<sub>Tổng là 29.996 vì 4 dòng bị bỏ: dòng thiếu dữ liệu, hoặc chỉ có dấu câu và ký hiệu.</sub>

Các tệp trong `data/`:

| Tệp | Số dòng | Nội dung |
|---|--:|---|
| `30000_data_gop_hoan_hao.csv` | 30.000 | Bình luận và nhãn ba khía cạnh. **Bản hiện tại chỉ dùng tệp này** |
| `DATA_CLEANED.csv` | 29.317 | Bản đầu, sau tiền xử lý |
| `DATA_TRAIN_AUGMENTED2.csv` | 75.540 | Bản đầu, sau tăng cường |
| `comments.csv` | 30.000 | Bình luận thô, đã mất dấu tiếng Việt khi lưu |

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

<sub>"3 mức" gộp điểm thành tệ (1–2), bình thường (3) và tốt (4–5). F1 ở đây là trung bình F1 của ba nhóm, nên nhóm ít câu cũng quan trọng như nhóm nhiều câu. Trong ngoặc là khoảng tin cậy 95%, bootstrap theo nội dung bình luận.</sub>

![So sánh các mô hình](reports/figures/model_comparison.png)

Chạy lại Logistic Regression cho ra đúng kết quả đã lưu:

![Huấn luyện lại Logistic Regression trong notebook](assets/notebook-train.png)

**Mô hình nhỏ trên web đạt kết quả ngang ViSoBERT**, dù ít tham số hơn khoảng 200 lần. So trên cùng các câu, F1 chênh +1,1 điểm (khoảng tin cậy 95%: +0,0 đến +2,2), tức là gần như ngang nhau.

![Số tham số và điểm của từng mô hình](reports/figures/size_vs_score.png)


| Mô hình | Cách đọc câu | Tham số | Thời gian học |
|---|---|--:|--:|
| Bản chưng cất (chạy trên web) | Cụm từ và cụm chữ (TF-IDF), một lớp 24 nơron, học từ ViSoBERT | 480.474 | khoảng 3 phút |
| ViSoBERT | Transformer cho tiếng Việt mạng xã hội, tinh chỉnh 3 vòng | 97.579.794 | khoảng 34 phút |
| Logistic Regression | Cụm từ và cụm chữ (TF-IDF), mô hình tuyến tính | 360.000 | dưới 1 phút |
| Bi-GRU | Mạng hồi quy hai chiều [[5]](#tham-khảo), học từ đầu | 595.218 | dưới 1 phút |
| TextCNN | Mạng tích chập trên từ [[6]](#tham-khảo), học từ đầu | 561.426 | dưới 1 phút |
| Bi-LSTM | Mạng hồi quy hai chiều [[7]](#tham-khảo), học từ đầu | 661.266 | dưới 1 phút |
| Linear SVM | Cụm từ và cụm chữ (TF-IDF), máy vector hỗ trợ | 360.000 | dưới 1 phút |

**Chi phí là khía cạnh khó nhất**, vì rất ít bình luận nhắc tới nó. Đây cũng là khía cạnh duy nhất mà ViSoBERT hơn mô hình nhỏ.

<p align="center"><img src="reports/figures/aspect_scores.png" width="600" alt="F1 theo từng khía cạnh"></p>

**Kiểm chứng độc lập bằng số sao.** Số sao không hề được dùng khi huấn luyện, nên có thể dùng để kiểm tra. Trên khoảng 325.000 bình luận mới, điểm của mô hình web phân biệt đánh giá 4–5 sao với 1–2 sao có AUC **0,938**, của ViSoBERT là **0,934** (1 là hoàn hảo, 0,5 là đoán mò). Hai biểu đồ dưới dùng điểm do ViSoBERT chấm.

![Điểm mô hình chấm so với số sao thật](reports/figures/stars_check.png)

### Mô hình sai ở đâu

![Câu nào dễ bị chấm sai và mức chắc chắn](reports/figures/reliability.png)

- **Khi sai thì thường sai ít.** 73% số lần sai chỉ lệch đúng một điểm. Chỉ 2,8% số điểm bị lật hẳn giữa tệ và tốt.
- **Câu vừa khen vừa chê khó nhất.** Có "nhưng", "tuy" thì tỷ lệ đúng 3 mức giảm từ 82% xuống 70%.
- **Gõ không dấu vẫn chấm được.** Trước khi học thêm câu bỏ dấu, độ chính xác 5 mức trên bản bỏ dấu của tập kiểm tra chỉ là 49,8%. Bây giờ là 63,6%, còn câu gốc là 64,3% (đo trước khi nén trọng số).
- **Mức chắc chắn đáng tin.** Mô hình nói chắc bao nhiêu thì đúng gần bấy nhiêu, lệch trung bình 1,7 điểm phần trăm.

Thử vài câu:

![Chấm thử vài câu trong notebook](assets/notebook-predict.png)

Vài câu chấm sai thật trong tập kiểm tra:

| Bình luận | Khía cạnh | Nhãn | Mô hình | Nhận xét |
|---|---|:-:|:-:|---|
| *app rất chi là hay ho,nhờ app mà mình vẫn ko biết phát âm* | Bài học | 2 | 5 | Nói mỉa |
| *Chê😘😘😘😘* | Bài học | 1 | 5 | Chữ chê, emoji khen |
| *hay nhưng bài lặp lại nhiều qá* | Bài học | 2 | 4 | Khen trước, chê sau |
| *Dùng miễn phí cũng khá ok* | Chi phí | 5 | 2 | Hay gặp "miễn phí" trong câu đòi miễn phí |
| *Mình hủy đăng kí lâu rồi mà sao nó vẫn trừ tiền tài khoản mình thế* | Ứng dụng | 5 | 1 | **Nhãn sai, mô hình đúng** |

Ma trận nhầm lẫn cho biết với mỗi nhãn thật (hàng), mô hình đoán thành gì (cột). Nhãn 0 là không nhắc tới. Ô trên đường chéo càng đậm càng tốt. Mức 4 hay bị đoán thành 5, vì chính người gán nhãn cũng khó phân biệt hai mức này.

![Ma trận nhầm lẫn](reports/figures/confusion_matrix.png)

Báo cáo chi tiết theo từng nhãn, đếm trên mọi dòng của tập kiểm tra và tính cả nhãn "không nhắc tới", nên khác bảng ở đầu mục:

![Classification report trong notebook](assets/notebook-report.png)

### Các thử nghiệm

Sáu cách dạy mô hình nhỏ. Học từ điểm của ViSoBERT giúp tỷ lệ đúng 5 mức tăng 3,4 điểm so với chỉ dùng nhãn đã gán. Cho học thêm câu bỏ dấu thì khoảng cách giữa câu có dấu và không dấu gần như biến mất.

![Sáu cách dạy mô hình nhỏ, đo trên câu gốc và câu bỏ dấu](reports/figures/experiments.png)

| Cách học | F1, 3 mức | Đúng 5 mức | F1 khi bỏ dấu | Đúng 5 mức khi bỏ dấu |
|---|:-:|:-:|:-:|:-:|
| Chỉ nhãn đã gán, tuyến tính | 69,5 | 60,2 | 58,2 | 48,4 |
| Chưng cất, tuyến tính | 72,0 | 63,6 | 63,6 | 49,8 |
| Chưng cất, lớp ẩn 24 | 72,0 | 63,6 | 64,2 | 49,8 |
| Chưng cất, lớp ẩn 24, thêm câu bỏ dấu | 73,0 | 64,3 | 72,6 | 63,6 |
| 32 nút, 30.000 đặc trưng | 72,6 | 64,2 | 71,8 | 63,4 |
| 32 nút, 30.000 đặc trưng, hai thầy | 73,2 | 64,4 | 72,5 | 63,9 |

<sub>Đo trước khi nén trọng số, nên chênh 0,1–0,2 điểm so với bản trên web.</sub>

Mạng 32 nút học từ hai thầy nhỉnh hơn 0,2 điểm nhưng tệp nặng gần gấp đôi, nên trang web vẫn dùng mạng 24 nút. Năm hướng khác cũng không giúp được gì rõ ràng.

Quá trình huấn luyện các mạng sâu. ViSoBERT chỉ cần ba vòng đã vượt xa các mạng học từ đầu:

![Quá trình huấn luyện](reports/figures/training_curves.png)

### Vì sao điểm thấp hơn báo cáo đầu tiên

Bản đầu của đồ án báo cáo SVM đạt 64,5% và PhoBERT [[8]](#tham-khảo) đạt 69,3%. Khi rà lại, dữ liệu đã được nhân bản **trước** khi chia tập, nên 79% câu kiểm tra nằm sẵn trong tập huấn luyện. Lỗi này gọi là rò rỉ dữ liệu.

<p align="center"><img src="reports/figures/leakage.png" width="640" alt="Accuracy trước và sau khi sửa lỗi rò rỉ dữ liệu"></p>

Cùng mô hình SVM đó, khi gặp câu mới chỉ còn 54,0%. Biểu đồ này đếm theo từng dòng như bản đầu, nên lệch nhẹ so với bảng trên.

### Trần của bài toán

Nhãn trong dữ liệu không hoàn toàn nhất quán. Với những câu lặp lại giống hệt nhau, nhãn chỉ trùng với nhãn phổ biến nhất **72%** số lần: "ok" lúc là 3 điểm, lúc là 4 điểm. Vì vậy nhóm 3 mức đáng tin hơn thang 5 mức khi dùng thực tế.

<p align="center"><img src="reports/figures/label_noise.png" width="640" alt="Tỷ lệ từng điểm được gán cho cùng một câu"></p>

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
pip install -e ".[train,observatory,notebook,dev]"

# 1. Thí nghiệm trên dữ liệu đã gán nhãn
python scripts/run_experiments.py                              # khoảng 5 phút trên CPU
python scripts/train_transformer.py --checkpoint visobert.pt   # nên có GPU

# 2. Đài quan sát
python scripts/crawl_reviews.py                                # khoảng 30 phút
python scripts/score_reviews.py --weights visobert.pt.best     # khoảng 45 phút trên CPU
python scripts/build_observatory.py

# 3. Mô hình web và số liệu
python scripts/distill.py
python scripts/export_web.py --model-only                      # nén trọng số cho web
python scripts/analyze_errors.py
python scripts/export_web.py
python scripts/build_quiz.py                                   # bộ câu đố đoán số sao

# 4. Vẽ lại biểu đồ và sơ đồ
jupyter nbconvert --to notebook --execute --inplace notebooks/Truc_quan_hoa.ipynb

pytest                                                         # cần thêm Node.js để đối chiếu với web
```

## Cấu trúc

```text
├── docs/                    Trang web, triển khai bằng GitHub Pages
│   ├── index.html           Chấm điểm
│   ├── dai-quan-sat.html    Đài quan sát
│   ├── hoc-ba.html          Học bạ
│   ├── do-vui.html          Đố vui
│   ├── model.js, weights.js Mô hình chạy trong trình duyệt và trọng số đã nén
│   └── observatory.js       Số liệu tổng hợp của 20 app
├── src/absa/
│   ├── text.py              Chuẩn hóa teencode, emoji, sinh đặc trưng
│   ├── data.py              Đọc dữ liệu, chia tập theo nội dung
│   ├── linear.py, neural.py Logistic Regression, SVM, TextCNN, Bi-LSTM, Bi-GRU, transformer
│   ├── student.py           Mô hình trò
│   ├── topics.py            Luật nhận diện 11 chủ đề bị chê
│   ├── metrics.py           Chỉ số và khoảng tin cậy
│   └── predict.py           Chấm một câu từ Python hoặc dòng lệnh
├── scripts/                 Thu thập, huấn luyện, chưng cất, tổng hợp số liệu
├── tests/                   52 kiểm thử, gồm đối chiếu Python với JavaScript
├── reports/
│   ├── figures/             Biểu đồ và sơ đồ, vẽ từ notebooks/Truc_quan_hoa.ipynb
│   ├── runs/                Kết quả và dự đoán của từng mô hình
│   └── MODEL_CARD.md, DATA_CARD.md, BAN_DAU.md
├── data/                    Dữ liệu đã gán nhãn
├── notebooks/
│   ├── Truc_quan_hoa.ipynb  Vẽ mọi biểu đồ và sơ đồ trong README
│   ├── Nhom08_BaoCaoThuongKy02.ipynb   Notebook của bản đầu
│   └── Crawl_Data.ipynb     Thu thập và gán nhãn dữ liệu của bản đầu
├── slides/, models/         Slide và tokenizer của bản đầu
├── assets/                  Ảnh chụp web, notebook và ảnh động trong README
└── LICENSE                  Giấy phép MIT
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

## Tham khảo

1. Pontiki, M., Galanis, D., Pavlopoulos, J., Papageorgiou, H., Androutsopoulos, I., & Manandhar, S. (2014). SemEval-2014 Task 4: Aspect Based Sentiment Analysis. *Proceedings of the 8th International Workshop on Semantic Evaluation*, 27–35. [doi:10.3115/v1/S14-2004](https://doi.org/10.3115/v1/S14-2004)
2. Phan, L. L., Pham, P. H., Nguyen, K. T.-T., Huynh, S. K., Nguyen, T. T., Nguyen, L. T., Huynh, T. V., & Nguyen, K. V. (2021). SA2SL: From Aspect-Based Sentiment Analysis to Social Listening System for Business Intelligence. *Lecture Notes in Computer Science*, 647–658. [doi:10.1007/978-3-030-82147-0_53](https://doi.org/10.1007/978-3-030-82147-0_53)
3. Nguyen, N., Phan, T., Nguyen, D.-V., & Nguyen, K. (2023). ViSoBERT: A Pre-Trained Language Model for Vietnamese Social Media Text Processing. *Proceedings of EMNLP 2023*, 5191–5207. [doi:10.18653/v1/2023.emnlp-main.315](https://doi.org/10.18653/v1/2023.emnlp-main.315)
4. Hinton, G., Vinyals, O., & Dean, J. (2015). Distilling the Knowledge in a Neural Network. [arXiv:1503.02531](https://arxiv.org/abs/1503.02531)
5. Cho, K., van Merrienboer, B., Gulcehre, C., Bahdanau, D., Bougares, F., Schwenk, H., & Bengio, Y. (2014). Learning Phrase Representations using RNN Encoder–Decoder for Statistical Machine Translation. *Proceedings of EMNLP 2014*, 1724–1734. [doi:10.3115/v1/D14-1179](https://doi.org/10.3115/v1/D14-1179)
6. Kim, Y. (2014). Convolutional Neural Networks for Sentence Classification. *Proceedings of EMNLP 2014*, 1746–1751. [doi:10.3115/v1/D14-1181](https://doi.org/10.3115/v1/D14-1181)
7. Hochreiter, S., & Schmidhuber, J. (1997). Long Short-Term Memory. *Neural Computation*, 9(8), 1735–1780. [doi:10.1162/neco.1997.9.8.1735](https://doi.org/10.1162/neco.1997.9.8.1735)
8. Nguyen, D. Q., & Nguyen, A. T. (2020). PhoBERT: Pre-trained language models for Vietnamese. *Findings of the Association for Computational Linguistics: EMNLP 2020*, 1037–1042. [doi:10.18653/v1/2020.findings-emnlp.92](https://doi.org/10.18653/v1/2020.findings-emnlp.92)

## Nhóm thực hiện

Nguyễn Lê Nguyên Khánh, Huỳnh Quốc Anh, Trần Quang Hưng. Lớp DHKHMT19A, Khoa Công nghệ Thông tin, Trường Đại học Công nghiệp TP.HCM.

Giảng viên hướng dẫn: TS. Đặng Thị Phúc

Môn: Học sâu

## Giấy phép

Mã nguồn phát hành theo [giấy phép MIT](LICENSE): ai cũng được dùng, sửa và chia sẻ, miễn là giữ lại dòng bản quyền. Một số phần đi kèm có điều kiện riêng:

| Phần | Điều kiện |
|---|---|
| Mã nguồn, biểu đồ và tài liệu của nhóm | MIT |
| Bình luận trong `data/` và câu trích trên web | Thuộc về người viết trên Google Play, chỉ nên dùng để học tập và nghiên cứu |
| Trọng số trong `docs/weights.js` | Học từ [ViSoBERT](https://huggingface.co/uitnlp/visobert), mô hình được tác giả phát hành theo AGPL-3.0 và cho mục đích nghiên cứu, nên chỉ nên dùng để học tập và nghiên cứu |
| Phông chữ trong `docs/fonts/` | SIL Open Font License 1.1 |

Dự án phục vụ học tập, không liên kết với các ứng dụng được nhắc tới.
