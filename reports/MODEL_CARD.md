# Thẻ mô hình

## Tóm tắt

| | |
|---|---|
| Nhiệm vụ | Cho điểm 1–5 hoặc "không nhắc tới" với ba khía cạnh: bài học, ứng dụng, chi phí |
| Ngôn ngữ | Tiếng Việt, gồm teencode, emoji và chữ không dấu |
| Kiến trúc | TF-IDF cụm 1–3 từ và 2–4 ký tự (20.000 đặc trưng), một lớp ẩn 24 nút ReLU, ba đầu ra softmax 6 lớp |
| Kích thước | 0,9 MB (int8), khoảng 0,55 MB khi trình duyệt tải về |
| Tệp | [`docs/weights.js`](../docs/weights.js), dùng chung cho web và Python |

## Cách huấn luyện

1. ViSoBERT được fine-tune trên 20.342 bình luận đã gán nhãn.
2. ViSoBERT chấm 341.975 nội dung mới từ đài quan sát, giữ lại toàn bộ xác suất làm nhãn mềm.
3. Mô hình nhỏ học từ cả hai nguồn, cộng thêm bản bỏ dấu của từng câu với trọng số một nửa. Mọi nội dung thuộc tập validation và test đều bị loại khỏi bước 2 và 3.

Các quyết định dựa trên tập validation, không dựa trên tập test. Kết quả từng cấu hình nằm trong [`distill.json`](distill.json).

## Kết quả

| Mô hình | F1, 3 mức | Đúng 3 mức | Đúng 5 mức | Lệch tối đa 1 điểm |
|---|:-:|:-:|:-:|:-:|
| **Bản chưng cất (chạy trên web)** | **72,8** (71,4–74,2) | **80,9** | **64,2** (62,9–65,5) | **90,3** |
| ViSoBERT | 71,8 (70,3–73,1) | 79,6 | 63,2 (61,8–64,5) | 89,9 |
| Logistic Regression | 70,5 (69,1–71,8) | 79,1 | 61,6 (60,3–62,9) | 89,2 |
| *Luôn đoán lớp đông nhất* | 43,0 (42,0–44,1) | 72,2 | 47,5 (46,1–48,9) | 72,6 |

Đo trên 5.658 bình luận với 3.731 nội dung chưa từng xuất hiện khi huấn luyện, mỗi nội dung tính một lần.

| Khía cạnh | F1 phát hiện có nhắc tới | F1, 3 mức | Đúng 5 mức | Số câu có nhắc tới |
|---|:-:|:-:|:-:|--:|
| Bài học | 93,2 | 69,7 | 69,2 | 5.204 |
| Ứng dụng | 85,4 | 70,5 | 57,8 | 4.804 |
| Chi phí | 82,1 | 58,3 | 70,2 | 468 |

**Ảnh hưởng của từng bước chưng cất**, đo trên tập kiểm tra, trước khi nén trọng số về int8:

| Cách học | F1, 3 mức | Đúng 5 mức | F1 khi bỏ dấu | Đúng 5 mức khi bỏ dấu |
|---|:-:|:-:|:-:|:-:|
| Chỉ nhãn đã gán, tuyến tính | 69,5 | 60,2 | 58,2 | 48,4 |
| Chưng cất, tuyến tính | 72,0 | 63,6 | 63,6 | 49,8 |
| Chưng cất, lớp ẩn 24 | 72,0 | 63,6 | 64,2 | 49,8 |
| Chưng cất, lớp ẩn 24, thêm câu bỏ dấu | 73,0 | 64,3 | 72,6 | 63,6 |
| 32 nút, 30.000 đặc trưng | 72,6 | 64,2 | 71,8 | 63,4 |
| 32 nút, 30.000 đặc trưng, hai thầy | 73,2 | 64,4 | 72,5 | 63,9 |

**So với ViSoBERT trên cùng các câu:** F1 theo 3 mức chênh +1,1 điểm, khoảng tin cậy 95% +0,0 đến +2,2.

**Kiểm chứng độc lập với số sao.** Trên các bình luận mới 1–2 sao và 4–5 sao, điểm mô hình phân biệt hai nhóm với AUC 0,938, của ViSoBERT là 0,934. Số sao không được dùng khi huấn luyện.

## Đã thử nhưng không dùng

Bản 5.0 thử thêm sáu hướng để tăng độ chính xác. Không hướng nào hơn rõ ràng, nên trang web giữ nguyên mô hình cũ.

| Hướng thử | Kết quả trên validation (F1, 3 mức) | Vì sao không dùng |
|---|---|---|
| Mạng 32 nút, 30.000 đặc trưng, học từ hai thầy | 74,1 lên 75,0 | Trên tập kiểm tra chỉ hơn 0,2 điểm, AUC với số sao không tăng (0,937 so với 0,938), tệp nặng 1,7 MB thay vì 0,9 MB |
| Ghép 2–3 mạng khác mầm khởi tạo | 73,7–73,8, từng mạng riêng 73,6–74,3 | Các mạng học cùng một thầy nên sai giống nhau |
| Chỉnh ngưỡng từng mức điểm | 75,0 xuống 74,2 khi đo chéo | Chỉnh theo nhiễu của tập validation |
| Tách câu theo vế rồi gộp điểm | 74,5–75,1, bản gốc 75,0 | Câu có "nhưng" cũng không khá hơn |
| Dùng số sao thật để sửa nhãn mềm | 74,1, không đổi | AUC trên 20% bình luận giữ riêng tăng từ 0,938 lên 0,941, nhưng đổi lại số sao không còn là phép kiểm chứng độc lập |
| Coi là có nhắc tới khi xác suất trên 50% | F1 phát hiện bài học 93,7 lên 95,1, ứng dụng 85,5 lên 89,5 | Con số tăng nhưng không tốt hơn: trả lời "có" cho mọi câu cũng đạt 93,5 và 89,5. Độ chính xác cân bằng của phần ứng dụng trên tập kiểm tra giảm từ 59,5 xuống 52,3. Trang web chỉ dùng quy tắc này để ghi chú "có thể nhắc tới" |

Mốc 74,1 là mô hình đang dùng; mốc 75,0 là bản 32 nút, dùng làm điểm xuất phát cho hai hướng chỉnh ngưỡng và tách vế. Mọi chênh lệch đều nằm trong sai số của tập validation (khoảng ±1,5 điểm). Muốn tiến thêm thì cần nhãn nhất quán hơn, không phải mô hình lớn hơn. Hướng đầu tiên có trong `scripts/distill.py`, các hướng còn lại là thử nghiệm nhanh, không kèm mã.

## Mức chắc chắn và các nhóm câu khó

Mô hình nói chắc bao nhiêu thì đúng gần bấy nhiêu: lệch trung bình 1,7 điểm phần trăm (ViSoBERT: 3,3).

| Loại câu | Đúng 3 mức | Khoảng tin cậy 95% | Số nội dung |
|---|:-:|:-:|--:|
| Câu có dấu | 80,9 | 79,8–81,9 | 3.382 |
| Cùng các câu đó, bỏ hết dấu | 80,4 | 79,3–81,4 | 3.382 |
| 1–3 từ | 82,8 | 79,8–85,5 | 559 |
| 4–10 từ | 83,2 | 81,7–84,7 | 1.765 |
| 11–25 từ | 77,7 | 75,7–79,8 | 1.012 |
| Trên 25 từ | 76,5 | 73,3–79,6 | 395 |
| Có “nhưng”, “tuy” | 69,5 | 66,3–72,9 | 328 |
| Không có “nhưng”, “tuy” | 82,2 | 81,1–83,3 | 3.403 |

Khi sai, 73% trường hợp chỉ lệch đúng một điểm. 2,8% số điểm bị lật hẳn giữa tệ và tốt. Số liệu đầy đủ nằm trong [`errors.json`](errors.json), tạo bằng `scripts/analyze_errors.py`.

## Nên và không nên dùng

Phù hợp để tổng hợp xu hướng trên nhiều bình luận, tìm nhanh lời chê, và học tập.

Không phù hợp để quyết định dựa trên một bình luận riêng lẻ, đánh giá con người, hoặc áp dụng cho lĩnh vực khác mà không kiểm tra lại.

Mã nguồn theo giấy phép MIT. Riêng trọng số được học từ ViSoBERT, mô hình được tác giả phát hành theo AGPL-3.0 và cho mục đích nghiên cứu, nên chỉ nên dùng để học tập và nghiên cứu.

## Điểm yếu đã biết

- Hay nhầm điểm 4 với 5, vì chính nhãn dữ liệu cũng không nhất quán ở ranh giới này.
- Câu vừa khen vừa chê (có "nhưng", "tuy") và câu dài trên 25 từ dễ sai hơn hẳn.
- Nhầm với câu đùa, lời khen nói ngược ("không có app này chắc rớt") và câu không liên quan tới app.
- Ít gặp lời khen về chi phí khi học (237 mẫu), nên phần này kém tin cậy nhất.
- Phần ứng dụng: khi bình luận không nhắc tới, mô hình vẫn chấm điểm trong khoảng 7 trên 10 trường hợp. F1 phát hiện của phần này nhìn cao chủ yếu vì đa số bình luận có nhắc tới ứng dụng.

## Tham khảo

Tài liệu về mô hình, cách huấn luyện và cách đánh giá nằm trong mục [Tham khảo](../README.md#tham-khảo) của README.
