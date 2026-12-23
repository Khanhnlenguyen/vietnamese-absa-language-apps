"""Hằng số dùng chung cho toàn bộ pipeline."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
REPORT_DIR = ROOT / "reports"
FIGURE_DIR = REPORT_DIR / "figures"
WEB_DIR = ROOT / "docs"

LABELED_CSV = DATA_DIR / "30000_data_gop_hoan_hao.csv"
AUGMENTED_CSV = DATA_DIR / "DATA_TRAIN_AUGMENTED2.csv"
CLEANED_CSV = DATA_DIR / "DATA_CLEANED.csv"

SEED = 42
ASPECTS = ["Lesson_Quality", "App_Performance", "Cost"]
ASPECT_VI = {
    "Lesson_Quality": "Bài học",
    "App_Performance": "Ứng dụng",
    "Cost": "Chi phí",
}
# Lớp 0 nghĩa là "không đề cập", lớp 1..5 là điểm cảm xúc.
N_CLASSES = 6

APP_NAMES = {
    "us.nobarriers.elsa": "ELSA Speak",
    "com.duolingo": "Duolingo",
    "com.lingodeer": "LingoDeer",
    "me.mycake": "Cake",
    "com.memrise.android.memrisecompanion": "Memrise",
}
