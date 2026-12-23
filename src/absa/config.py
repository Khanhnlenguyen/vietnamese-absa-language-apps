"""Hằng số dùng chung cho toàn bộ pipeline."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
REPORT_DIR = ROOT / "reports"
FIGURE_DIR = REPORT_DIR / "figures"
WEB_DIR = ROOT / "docs"
RAW_DIR = DATA_DIR / "raw"  # dữ liệu thô của đài quan sát, không đưa lên GitHub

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

# Đài quan sát: app -> (tên hiển thị, nhóm)
OBSERVATORY_APPS = {
    "com.duolingo": ("Duolingo", "Đa ngôn ngữ"),
    "me.mycake": ("Cake", "Tiếng Anh"),
    "us.nobarriers.elsa": ("ELSA Speak", "Tiếng Anh"),
    "com.selabs.speak": ("Speak", "Tiếng Anh"),
    "com.stepup.tofuapp": ("The Coach", "Tiếng Anh"),
    "com.mochimochi.android.en": ("MochiVocab", "Tiếng Anh"),
    "ru.zengalt.simpler": ("Simpler", "Tiếng Anh"),
    "com.ewa.ewaapp": ("EWA", "Tiếng Anh"),
    "com.hellochinese": ("HelloChinese", "Tiếng Trung"),
    "com.superchinese": ("SuperChinese", "Tiếng Trung"),
    "com.eup.heyjapan": ("HeyJapan", "Tiếng Nhật"),
    "com.mazii.dictionary": ("Mazii", "Tiếng Nhật"),
    "com.memrise.android.memrisecompanion": ("Memrise", "Đa ngôn ngữ"),
    "com.lingodeer": ("LingoDeer", "Đa ngôn ngữ"),
    "com.busuu.android.enc": ("Busuu", "Đa ngôn ngữ"),
    "com.atistudios.mondly.languages": ("Mondly", "Đa ngôn ngữ"),
    "com.quizlet.quizletandroid": ("Quizlet", "Đa ngôn ngữ"),
    "com.hellotalk": ("HelloTalk", "Đa ngôn ngữ"),
    "com.earlystart.android.monkeyjunior": ("Monkey Junior", "Trẻ em"),
    "com.edupia.babilala": ("Babilala", "Trẻ em"),
}
