# Kết quả bản đầu (Báo cáo Thường kỳ 2, 24/03/2026)

Trang này giữ lại nguyên số liệu trong [notebook](../notebooks/Nhom08_BaoCaoThuongKy02.ipynb) và [slide](../slides/Nhom08_BaoCaoThuongKy02.pptx) để đối chiếu. **Không nên so sánh trực tiếp với bảng trong README**, vì cách chia dữ liệu và cách tính điểm đã thay đổi.

Precision, Recall và F1 là trung bình có trọng số.

| Mô hình | Accuracy | Precision | Recall | F1 | Huấn luyện (s) | Kích thước (MB) |
|---|:-:|:-:|:-:|:-:|--:|--:|
| PhoBERT | 0,6930 | 0,6940 | 0,6930 | 0,6920 | 6.240 | 543 |
| Bi-GRU ¹ | 0,6617 | 0,6512 | 0,6617 | 0,6523 | 255 | 31,80 |
| FastText + LSTM | 0,6456 | 0,6500 | 0,6456 | 0,6414 | 380 | 11,44 |
| SVM + TF-IDF | 0,6451 | 0,6423 | 0,6451 | 0,6414 | 124 | 0,76 |
| TextCNN | 0,6391 | 0,6382 | 0,6391 | 0,6311 | 539 | 32,18 |
| FastText + CNN + LSTM ² | 0,6343 | 0,6350 | 0,6340 | 0,6320 | 140 | 11,44 |
| Logistic Regression + TF-IDF | 0,6214 | 0,6233 | 0,6214 | 0,6178 | 19 | 0,76 |
| TextRCNN | 0,6214 | 0,6190 | 0,6214 | 0,6120 | 820 | 33,88 |
| *Bi-LSTM (chỉ 2 lớp)* ³ | *0,7449* | *0,7462* | *0,7449* | *0,7445* | *733* | *32,55* |

1. Chỉ gồm khía cạnh `Lesson_Quality`, dữ liệu chưa tăng cường.
2. Dùng cách chia dữ liệu khác (11.638 mẫu test).
3. Cell lọc nhãn bị chạy lặp nên chỉ còn các mẫu điểm 4 và 5. Đây là kết quả phân loại 2 lớp, còn kết luận "Bi-LSTM tốt nhất" trong notebook và slide là do so sánh nhầm.

## Bốn vấn đề đã tìm ra

| Vấn đề | Ảnh hưởng | Cách xử lý ở bản 2 |
|---|---|---|
| Tăng cường và chuyển dạng dài trước khi chia tập | 79% câu test đã có trong train; SVM giảm từ 64,1% xuống 54,0% khi gặp câu mới | Chia theo nội dung bình luận, không tăng cường |
| Danh sách stopword xóa chữ "hay" | Mất từ khen phổ biến nhất trong 5.618 bình luận | Không lọc stopword |
| Bi-LSTM chỉ còn 2 lớp | Kết luận sai về mô hình tốt nhất | Một script chạy mọi mô hình trên cùng một tập |
| Mô hình không biết đang chấm khía cạnh nào | Cùng một câu mang nhiều nhãn trái nhau | Ba đầu ra riêng cho ba khía cạnh |

## PhoBERT

![Accuracy và loss của PhoBERT](../assets/figures/phobert_training_curves.png)

![Ma trận nhầm lẫn của PhoBERT](../assets/figures/phobert_confusion_matrix.png)

`vinai/phobert-base` hiện yêu cầu đăng nhập và xin quyền trên Hugging Face, nên bản 2 chưa huấn luyện lại mô hình này. Người có quyền truy cập có thể chạy:

```bash
python scripts/train_transformer.py --model vinai/phobert-base --name PhoBERT
```

PhoBERT cần đầu vào đã tách từ (ví dụ bằng `underthesea`), trong khi script truyền văn bản gốc, nên cần thêm bước này để có kết quả tốt nhất.
