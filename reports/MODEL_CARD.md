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

Cấu hình được chọn theo tập validation, không theo tập test. Kết quả từng cấu hình nằm trong [`distill.json`](distill.json).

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

**So với ViSoBERT trên cùng các câu:** F1 theo 3 mức chênh +1,1 điểm, khoảng tin cậy 95% +0,0 đến +2,2.

**Kiểm chứng độc lập với số sao.** Trên các bình luận mới 1–2 sao và 4–5 sao, điểm mô hình phân biệt hai nhóm với AUC 0,938, của ViSoBERT là 0,934. Số sao không được dùng khi huấn luyện.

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

## Điểm yếu đã biết

- Hay nhầm điểm 4 với 5, vì chính nhãn dữ liệu cũng không nhất quán ở ranh giới này.
- Câu vừa khen vừa chê (có "nhưng", "tuy") và câu dài trên 25 từ dễ sai hơn hẳn.
- Nhầm với câu đùa, lời khen nói ngược ("không có app này chắc rớt") và câu không liên quan tới app.
- Ít gặp lời khen về chi phí khi học (237 mẫu), nên phần này kém tin cậy nhất.
- Khi bình luận không nhắc rõ khía cạnh nào, mô hình thường vẫn chấm phần ứng dụng.
