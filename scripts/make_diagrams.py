"""Vẽ ba hình SVG có chuyển động cho README: bìa, sơ đồ hệ thống và đường đi của một câu qua mô hình.

Mọi con số trong hình lấy từ dữ liệu và từ đúng bộ trọng số đang chạy trên web, không có hình minh họa giả:
biểu đồ bình luận theo tháng, bảng màu của các app, độ chú ý của ViSoBERT, đặc trưng, nơron và xác suất.

Quy ước: tọa độ theo lưới 4, nét 1px, không đổ bóng, bo góc tối đa 8, một màu nhấn. Chữ được đổi thành nét vẽ
từ phông trong docs/fonts nên hiện giống nhau trên mọi máy.

    python scripts/make_diagrams.py     # ghi reports/figures/*.svg và *-dark.svg, bản .en cho README tiếng Anh
"""

import json
import math
import sys
from collections import Counter
from html import escape
from pathlib import Path

import numpy as np
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from absa.config import FIGURE_DIR, WEB_DIR  # noqa: E402
from absa.predict import Predictor  # noqa: E402
from absa.text import features, tokenize  # noqa: E402

THEMES = {
    "": dict(page="#ffffff", grid="#e7f1fa", line="#b9d4ec", ink="#0f2742", soft="#4a5f78", fill="#e6f1fd", margin="#f07f7a",
             bad="#c81e1e", bad_fill="#fdecea", good="#0b63ce",
             level=["#b4c5d6", "#d62828", "#f58549", "#f7c948", "#6db3f2", "#0b63ce"]),
    "-dark": dict(page="#1b2b27", grid="#22362f", line="#40605a", ink="#f2f6f0", soft="#b4c8be", fill="#25403a", margin="#b5574f",
                  bad="#ff958a", bad_fill="#3d2f2a", good="#8cc8ff",
                  level=["#5f776e", "#f2604f", "#d97845", "#e6b93c", "#3a78b5", "#5aaef9"]),
}


def heat(c, p):
    """Kem, cam rồi đỏ: càng nhiều lời chê càng đậm, giống bảng màu trên web."""
    stops = ["#fff3e8" if c["page"] == "#ffffff" else "#2a3f37", c["level"][2], c["level"][1]]
    i, t = (0, p * 2) if p < 0.5 else (1, p * 2 - 1)
    a, b = ([int(x[k:k + 2], 16) for k in (1, 3, 5)] for x in (stops[i], stops[i + 1]))
    return "#" + "".join(f"{round(u + (v - u) * t):02x}" for u, v in zip(a, b))


DIGIT = {  # chữ số viết tay, giống docs/ui.js
    1: ["M19 24C27 20 32 14 35 8C34 28 32 50 31 72"],
    2: ["M14 24C16 8 44 4 45 22C46 40 22 54 12 70C24 66 38 70 49 68"],
    3: ["M15 14C30 4 46 10 43 23C41 33 30 37 24 37C38 35 50 44 46 57C42 72 22 75 11 64"],
    4: ["M36 8C30 24 20 38 10 49C24 47 38 48 51 46", "M37 30C37 46 36 60 34 74"],
    5: ["M21 12C20 22 18 30 17 38C28 29 47 34 46 52C45 70 22 76 11 65", "M21 12C30 11 39 11 47 8"],
}
# Độ chú ý giữa các từ của ViSoBERT sau khi huấn luyện, trung bình mọi đầu chú ý ở bốn lớp cuối.
ATTENTION_WORDS = ["app", "hay", "nhưng", "gói", "pro", "đắt", "quá"]
ATTENTION = {(0, 1): 0.124, (0, 2): 0.100, (0, 3): 0.084, (0, 4): 0.082, (0, 5): 0.075, (0, 6): 0.062, (1, 2): 0.101,
             (1, 3): 0.074, (1, 4): 0.082, (1, 5): 0.068, (1, 6): 0.056, (2, 3): 0.109, (2, 4): 0.092, (2, 5): 0.085,
             (2, 6): 0.057, (3, 4): 0.082, (3, 5): 0.082, (3, 6): 0.050, (4, 5): 0.066, (4, 6): 0.043, (5, 6): 0.048}
EXAMPLE = "Bài học dễ hiểuuu nhưng vào app hay bị lỗi, qc nhìu quá 😡"
CSS = """
.pen{stroke-dasharray:1 2;animation:pen 9s ease-out infinite}
.wave{animation:wave 9s ease-in-out infinite}
@keyframes pen{0%,VAR%{stroke-dashoffset:1.02}END%,100%{stroke-dashoffset:0}}
@keyframes wave{0%,100%{opacity:.5}50%{opacity:1}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.dot{display:none}}
""".replace("VAR", "4").replace("END", "12")

VI = dict(
    cover_title="Đài quan sát app học ngoại ngữ",
    cover_line="AI đọc 623.000 bình luận tiếng Việt để biết người học khen gì, chê gì, và từ khi nào",
    aspects=["Bài học", "Ứng dụng", "Chi phí"],
    sys_title="Thầy lớn dạy trò nhỏ",
    sys_line="ViSoBERT học từ câu có nhãn, chấm 623.000 câu mới, rồi truyền lại cho mô hình đủ nhẹ để chạy trên điện thoại.",
    zone_data="Dữ liệu", zone_train="Chạy một lần trên máy tính", zone_web="Chạy trên trang web",
    labeled="30.000 bình luận có nhãn", labeled_tag="5 app", fresh="623.000 bình luận mới", fresh_tag="20 app",
    fresh_note="số bình luận mỗi tháng",
    teacher_tag="Thầy", teacher_note="đọc cả câu, từ nào cũng nhìn các từ khác", teacher_size="97,6 triệu tham số",
    student="Mô hình 0,9 MB", student_tag="Trò", student_note="ít tham số hơn thầy 200 lần",
    store="Số liệu 20 app", store_tag="2019–2026", store_note="đỏ là nhiều đánh giá 1–2 sao",
    pages=[["Chấm điểm", "Đố vui"], ["Đài quan sát", "Học bạ"]],
    teach="dạy", feed="chấm", soft="dạy lại", scores="ghi điểm",
    quote=[("Học rất ổn luôn", 5), ("Giá học phí cao", 2), ("App load quá chậm", 1)],
    way_title="Một bình luận đi qua mô hình", way_line="Số liệu thật của câu dưới đây, tính bằng đúng bộ trọng số đang chạy trên web.",
    steps=["Bạn gõ", "Chuẩn hóa", "Tách cụm", "24 nơron", "Chấm điểm"],
    grams="{n} trong 20.000 cụm từ và cụm chữ có mặt",
    neurons="màu càng rõ, phản ứng càng mạnh", none="–",
    rule="Cột cao nhất là điểm. Nếu đó là cột “–” thì câu không nhắc tới phần này.",
    alt_cover="Đài quan sát app học ngoại ngữ. Một bình luận được chấm bằng bút đỏ và bút xanh.",
    alt_sys="Bình luận có nhãn dạy ViSoBERT. ViSoBERT chấm 623.000 bình luận mới. Kết quả dạy lại mô hình 0,9 MB chạy trên web và tạo thành số liệu của 20 app.",
    alt_way="Câu ví dụ được chuẩn hóa, tách thành cụm, đi qua 24 nơron rồi ra điểm cho bài học, ứng dụng và chi phí.",
)
EN = dict(
    VI,
    cover_title="Language App Observatory",
    cover_line="What Vietnamese learners praise and complain about, read from 623,000 Google Play reviews",
    aspects=["Lessons", "App", "Cost"],
    sys_title="A large teacher trains a small student",
    sys_line="ViSoBERT learns from labelled reviews, scores 623,000 new ones, then teaches a model light enough for a phone.",
    zone_data="Data", zone_train="Runs once, on a computer", zone_web="Runs on the website",
    labeled="30,000 labelled reviews", labeled_tag="5 apps", fresh="623,000 new reviews", fresh_tag="20 apps",
    fresh_note="reviews per month",
    teacher_tag="Teacher", teacher_note="every word looks at every other word", teacher_size="97.6 million parameters",
    student="0.9 MB model", student_tag="Student", student_note="200 times fewer parameters",
    store="Figures for 20 apps", store_note="red marks many 1–2 star ratings",
    pages=[["Score a review", "Quiz"], ["Observatory", "Report cards"]],
    teach="trains", feed="scored by", soft="teaches", scores="records",
    way_title="One review on its way through the model",
    way_line="Real values from the live model. The review says: “easy lessons, but the app keeps failing and there are too many ads”.",
    steps=["You type", "Normalise", "Split", "24 neurons", "Score"],
    grams="{n} of 20,000 word and letter groups are present",
    neurons="more colour, stronger response",
    rule="The tallest bar is the score. If it is the “–” bar, the review does not mention that aspect.",
    alt_cover="Language App Observatory. A review is marked with red and blue pens.",
    alt_sys="Labelled reviews train ViSoBERT, which scores 623,000 new reviews. The results teach a 0.9 MB web model and become figures for 20 apps.",
    alt_way="The sample review is normalised, split into groups, passed through 24 neurons and scored for lessons, app and cost.",
)


def read_js(name):
    s = (WEB_DIR / name).read_text(encoding="utf-8")
    return json.loads(s[s.index("{") : s.rindex("}") + 1])


class Fonts:
    def __init__(self):
        folder = WEB_DIR / "fonts"
        self.faces = {"hand": [TTFont(folder / f"patrick-hand-{s}-400-normal.woff2") for s in ("latin", "vietnamese")]}
        for w in (400, 560, 680):
            files = [TTFont(folder / f"lexend-{s}-wght-normal.woff2") for s in ("latin", "vietnamese")]
            self.faces[w] = [instancer.instantiateVariableFont(f, {"wght": w}) for f in files]

    def glyphs(self, s, face):
        for ch in s:
            font = next((f for f in self.faces[face] if ord(ch) in f.getBestCmap()), None)
            if font is None:
                raise ValueError(f"Phông {face} thiếu ký tự {ch!r}")
            name = font.getBestCmap()[ord(ch)]
            yield ch, font, name, font["hmtx"][name][0]

    def width(self, s, size, face=400):
        return sum(a for *_, a in self.glyphs(s, face)) * size / 1000


class Drawing:
    """Gom các phần tử SVG; mỗi chữ cái chỉ lưu nét một lần rồi dùng lại."""

    def __init__(self, fonts, theme, width, height, title):
        self.f, self.c, self.w, self.h, self.title = fonts, THEMES[theme], width, height, title
        self.items, self.shapes = [], {}

    def add(self, *parts):
        self.items.extend(parts)

    def text(self, s, x, y, size=13, face=400, fill="ink", anchor="start"):
        k, w = size / 1000, self.f.width(s, size, face)
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        out, at = [], 0
        for ch, font, name, advance in self.f.glyphs(s, face):
            key = (face, ch)
            if key not in self.shapes:
                pen = SVGPathPen(font.getGlyphSet())
                font.getGlyphSet()[name].draw(pen)
                self.shapes[key] = (f"g{len(self.shapes)}", pen.getCommands())
            if self.shapes[key][1]:
                out.append(f'<use href="#{self.shapes[key][0]}" x="{at}"/>')
            at += advance
        self.add(f'<g fill="{self.c.get(fill, fill)}" transform="translate({x:.1f} {y}) scale({k:.4f} -{k:.4f})">{"".join(out)}</g>')
        return w

    def lines(self, s, x, y, width, size=13, lead=18, **style):
        line = ""
        for word in s.split(" "):
            if line and self.f.width(f"{line} {word}", size, style.get("face", 400)) > width:
                self.text(line, x, y, size, **style)
                line, y = word, y + lead
            else:
                line = f"{line} {word}".strip()
        self.text(line, x, y, size, **style)
        return y

    def rect(self, x, y, w, h, stroke="line", fill="none", r=0, extra=""):
        c = self.c
        self.add(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{c.get(fill, fill)}" stroke="{c.get(stroke, stroke)}"{extra}/>')

    def path(self, d, stroke="ink", width=1, extra=""):
        self.add(f'<path d="{d}" fill="none" stroke="{self.c.get(stroke, stroke)}" stroke-width="{width:g}"{extra}/>')

    def tag(self, s, x, y, stroke="ink", anchor="start"):
        w = math.ceil((self.f.width(s, 11, 560) + 16) / 4) * 4
        x = x - w if anchor == "end" else x
        self.rect(x, y, w, 20, stroke, "page", 4)
        self.text(s, x + w / 2, y + 14, 11, 560, stroke, "middle")
        return w

    def dot(self, d, seconds=3, begin=0.0, fill="ink"):
        self.add(f'<circle class="dot" r="3" fill="{self.c[fill]}"><animateMotion path="{d}" dur="{seconds}s" begin="{begin}s" repeatCount="indefinite"/></circle>')

    def arrow(self, x1, x2, y, label, stroke="ink", begin=0.0):
        self.path(f"M{x1} {y}H{x2 - 1}", stroke)
        self.path(f"M{x2 - 7} {y - 4}L{x2 - 1} {y}L{x2 - 7} {y + 4}", stroke)
        self.dot(f"M{x1} {y}H{x2 - 4}", 2.4, begin, stroke)
        self.text(label, (x1 + x2) / 2 - 2, y - 10, 12, 560, stroke, "middle")

    def digit(self, n, x, y, height, stroke, delay=0.0):
        k = height / 80
        for i, d in enumerate(DIGIT[n]):
            self.add(f'<path class="pen" style="animation-delay:{delay + i * 0.35:.2f}s" pathLength="1" transform="translate({x:g} {y:g}) scale({k:.3f})" d="{d}" fill="none" stroke="{self.c.get(stroke, stroke)}" stroke-width="{2.6 / k:.1f}" stroke-linecap="round" stroke-linejoin="round"/>')

    def save(self, name):
        c, w, h = self.c, self.w, self.h
        shapes = "".join(f'<path id="{i}" d="{d}"/>' for i, d in self.shapes.values() if d)
        grid = f'<pattern id="paper" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 .5H.5V20" fill="none" stroke="{c["grid"]}"/></pattern>'
        body = "\n".join(self.items)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t">'
               f'<title id="t">{escape(self.title)}</title><style>{CSS}</style><defs>{grid}{shapes}</defs>'
               f'<rect width="{w}" height="{h}" rx="8" fill="{c["page"]}"/><rect width="{w}" height="{h}" rx="8" fill="url(#paper)"/>'
               f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="8" fill="none" stroke="{c["line"]}"/>\n{body}\n</svg>\n')
        (FIGURE_DIR / name).write_text(svg, encoding="utf-8")


def trace(model, text):
    """Chạy một câu qua mô hình và giữ lại mọi bước trung gian."""
    tf = Counter(f for f in features(text) if f in model.vocab)
    x = {f: (1 + math.log(n)) * model.idf[model.vocab[f]] for f, n in tf.items()}
    norm = math.sqrt(sum(v * v for v in x.values()))
    x = {f: v / norm for f, v in x.items()}
    push = {f: v * model.emb[model.vocab[f]] * model.emb_scale for f, v in x.items()}  # đặc trưng đẩy từng nơron bao nhiêu
    hidden = np.maximum(model.bias + sum(push.values()), 0)
    return x, push, hidden, model.predict_proba(text)


def tone(score):
    return "bad" if score <= 2 else "good" if score >= 4 else "soft"


def cover(fonts, theme, t, suffix, model):
    d = Drawing(fonts, theme, 880, 256, t["alt_cover"])
    d.path("M40.5 1V255", "margin", 2)
    d.text(t["cover_title"], 64, 84, 54 if fonts.width(t["cover_title"], 54, "hand") < 760 else 48, "hand")
    d.text(t["cover_line"], 64, 120, 15, 400, "soft")
    sentence = "Bài học rất hay, app mượt, tiếc là giá hơi đắt"
    words, score = sentence.split(), model.predict_proba(sentence).argmax(1)
    effect = {}
    for i in range(3):  # bỏ từng từ rồi xem điểm kỳ vọng đổi bao nhiêu, giống trang chấm điểm
        def expected(s, i=i):
            p = model.predict_proba(s)[i]
            return (p[1:] * np.arange(1, 6)).sum() / p[1:].sum()
        for j, w in enumerate(words):
            e = expected(sentence) - expected(" ".join(words[:j] + words[j + 1 :]))
            if abs(e) > abs(effect.get(j, 0)):
                effect[j] = e
    top, x = max(map(abs, effect.values())), 64
    d.path("M64 212.5H528", "line")
    for j, w in enumerate(words):
        width, share = d.text(w, x, 200, 27, "hand"), abs(effect[j]) / top
        if share > 0.18:
            style = f' class="pen" pathLength="1" stroke-linecap="round" style="animation-delay:{j * 0.12:.2f}s"'
            if effect[j] > 0:
                d.path(f"M{x:.0f} 209Q{x + width / 2:.0f} 206 {x + width:.0f} 208", "good", 1.6 + 1.6 * share, style)
            else:
                n, step = max(2, round(width / 12)), width / max(2, round(width / 12))
                wave = "".join(f"Q{x + (k + 0.5) * step:.1f} {213 if k % 2 else 205} {x + (k + 1) * step:.1f} 209" for k in range(n))
                d.path(f"M{x:.1f} 209{wave}", "bad", 1.6 + 1.6 * share, style)
        x += width + 8
    for i, name in enumerate(t["aspects"]):
        left = 568 + i * 92
        d.rect(left, 152.5, 92, 80, "ink", "page")
        d.text(name, left + 46, 172, 12, 560, "ink", "middle")
        if score[i]:
            d.digit(int(score[i]), left + 28, 180, 46, tone(score[i]), 0.9 + i * 0.4)
        else:
            d.text("–", left + 46, 212, 24, "hand", "soft", "middle")
    d.save(f"cover{suffix}{theme}.svg")


def system(fonts, theme, t, suffix, obs):
    d = Drawing(fonts, theme, 880, 528, t["alt_sys"])
    c, apps = d.c, obs["apps"]
    d.text(t["sys_title"], 32, 48, 25, 680)
    d.text(t["sys_line"], 32, 74, 13, 400, "soft")
    for x, w, name in ((24, 248, t["zone_data"]), (608, 248, t["zone_web"])):
        d.rect(x + 0.5, 100.5, w, 404, "line", "none", 8, ' stroke-dasharray="4 4"')
        d.text(name, x + 16, 122, 12, 560, "soft")
    d.text(t["zone_train"], 440, 122, 12, 560, "soft", "middle")

    # Câu đã gán nhãn: ba câu thật trong tập dữ liệu
    d.rect(40.5, 136.5, 216, 168, "ink", "page", 4)
    d.text(t["labeled"], 56, 162, 14, 680)
    for i, (quote, score) in enumerate(t["quote"]):
        y = 200 + i * 28
        d.path(f"M56 {y + 8.5}H212", "line")
        d.text(quote, 56, y, 17, "hand")
        d.digit(score, 224, y - 16, 24, tone(score), 0.4 + i * 0.4)
    d.tag(t["labeled_tag"], 56, 272)

    # Câu mới: số bình luận từng tháng
    d.rect(40.5, 320.5, 216, 168, "ink", "page", 4)
    d.text(t["fresh"], 56, 346, 14, 680)
    month = np.sum([a["month"] for a in apps.values()], 0)
    for i, n in enumerate(month):
        h = 64 * n / month.max()
        d.add(f'<rect x="{56 + i * 1.92:.2f}" y="{428 - h:.1f}" width="1.4" height="{h:.1f}" fill="{c["ink"]}"/>')
    d.path("M56 428.5H240", "ink")
    d.text("2019", 56, 444, 11, 400, "soft")
    d.text("2026", 240, 444, 11, 400, "soft", "end")
    w = d.tag(t["fresh_tag"], 56, 456)
    d.text(t["fresh_note"], 64 + w, 470, 11, 400, "soft")

    # Thầy: khung nhấn duy nhất của hình
    d.rect(336.5, 136.5, 208, 352, "bad", "bad_fill", 4)
    d.tag(t["teacher_tag"], 352, 152, "bad")
    d.text("ViSoBERT", 352, 202, 24, 680)
    d.lines(t["teacher_note"], 352, 224, 176, 12, 16, fill="soft")
    widths = [fonts.width(w, 16, "hand") for w in ATTENTION_WORDS]
    gap, x, mid = (176 - sum(widths)) / (len(widths) - 1), 352, []
    for w, word in zip(widths, ATTENTION_WORDS):
        d.text(word, x, 374, 16, "hand")
        mid.append(x + w / 2)
        x += w + gap
    low, high = min(ATTENTION.values()), max(ATTENTION.values())
    for (a, b), v in sorted(ATTENTION.items(), key=lambda e: e[1]):
        share, rise = (v - low) / (high - low), 20 + 15 * (b - a)
        d.path(f"M{mid[a]:.1f} 356C{mid[a]:.1f} {356 - rise} {mid[b]:.1f} {356 - rise} {mid[b]:.1f} 356", "bad", 0.6 + 2 * share,
               f' opacity="{0.15 + 0.85 * share:.2f}"')
    d.path("M352 392.5H528", "line")
    d.text(t["aspects"][0], 352, 424, 13, 560)
    d.digit(4, 412, 402, 32, "good", 1.2)
    d.text(t["aspects"][2], 452, 424, 13, 560)
    d.digit(2, 504, 402, 32, "bad", 1.6)
    d.text(t["teacher_size"], 352, 468, 12, 400, "soft")

    # Trò: mạng nhỏ
    d.rect(624.5, 136.5, 216, 168, "ink", "page", 4)
    d.text(t["student"], 640, 162, 14, 680)
    d.tag(t["student_tag"], 824, 148, "ink", "end")
    layers = [[(652 + i * 15.6, 188) for i in range(11)], [(672 + i * 23.2, 212) for i in range(6)], [(700 + i * 30, 236) for i in range(3)]]
    for a, b in zip(layers, layers[1:]):
        d.path("".join(f"M{x1:.0f} {y1}L{x2:.0f} {y2}" for x1, y1 in a for x2, y2 in b), "line", 0.7, ' class="wave"')
    for layer, r in zip(layers, (2.5, 4, 5)):
        for x, y in layer:
            d.add(f'<circle cx="{x:.1f}" cy="{y}" r="{r}" fill="{c["good"]}"/>')
    d.text(t["student_note"], 640, 262, 11, 400, "soft")

    # Số liệu: bảng màu thật của vài app theo quý
    d.rect(624.5, 320.5, 216, 168, "ink", "page", 4)
    d.text(t["store"], 640, 346, 14, 680)
    chosen = ["com.duolingo", "com.quizlet.quizletandroid", "com.hellotalk", "us.nobarriers.elsa", "me.mycake", "com.mazii.dictionary"]
    for r, app in enumerate(a for a in chosen if a in apps):
        n, low = (np.array(apps[app][k]).reshape(-1, 3).sum(1) for k in ("month", "low"))
        for q in range(len(n)):
            if n[q] >= 5:
                p = min(1, low[q] / n[q] / 0.4)
                d.add(f'<rect x="{640 + q * 5.75:.2f}" y="{360 + r * 11}" width="5" height="10" fill="{heat(c, p)}"/>')
    d.text(t["store_note"], 640, 446, 11, 400, "soft")
    for pages, y in zip(t["pages"], (276, 460)):
        x = 640
        for name in pages:
            x += d.tag(name, x, y, "good") + 8

    d.arrow(257, 336, 220, t["teach"])
    d.arrow(257, 336, 404, t["feed"], begin=0.6)
    d.arrow(545, 624, 220, t["soft"], "bad", 1.2)
    d.arrow(545, 624, 404, t["scores"], "bad", 1.8)
    d.save(f"system-overview{suffix}{theme}.svg")


def pathway(fonts, theme, t, suffix, model):
    d = Drawing(fonts, theme, 880, 668, t["alt_way"])
    c = d.c
    x, push, hidden, proba = trace(model, EXAMPLE)
    score = proba.argmax(1)
    d.text(t["way_title"], 32, 48, 25, 680)
    d.text(t["way_line"], 32, 74, 13, 400, "soft")
    left, right, rows = 192, 848, [128, 188, 264, 368, 472]
    d.path(f"M44.5 {rows[0]}V{rows[-1]}", "line")
    d.dot(f"M44.5 {rows[0]}V{rows[-1]}", 9, 0, "bad")
    for i, (name, y) in enumerate(zip(t["steps"], rows)):
        d.add(f'<circle cx="44.5" cy="{y}" r="12" fill="{c["page"]}" stroke="{c["ink"]}"/>')
        d.text(str(i + 1), 44.5, y + 4.5, 12.5, 560, "ink", "middle")
        d.text(name, 68, y + 5, 14, 680)
    d.lines(t["grams"].format(n=len(x)), 68, rows[2] + 24, 116, 11, 15, fill="soft")
    d.lines(t["neurons"], 68, rows[3] + 24, 116, 11, 15, fill="soft")

    # 1 và 2: câu gốc và từng từ sau chuẩn hóa, thẳng cột với nhau
    raw = EXAMPLE.split()
    clean = [" ".join(tokenize(w)) for w in raw]
    assert " ".join(clean).split() == tokenize(EXAMPLE)
    slot = [max(fonts.width(a, 23, "hand") if a != "😡" else 24, fonts.width(b, 12.5, 560) + 12 if b != "😡" else 24) for a, b in zip(raw, clean)]
    gap, at = (right - left - sum(slot)) / (len(slot) - 1), left
    for a, b, w in zip(raw, clean, slot):
        cx, changed = at + w / 2, a.lower().strip(",") != b
        if a == "😡":
            for y in (rows[0], rows[1]):
                d.add(f'<circle cx="{cx:.1f}" cy="{y}" r="10" fill="{c["level"][1]}"/>')
                d.path(f"M{cx - 6:.1f} {y - 4}l4 2M{cx + 6:.1f} {y - 4}l-4 2M{cx - 4:.1f} {y + 5}q4 -4 8 0", "page", 1.6, ' stroke-linecap="round"')
                d.add(f'<circle cx="{cx - 3:.1f}" cy="{y}" r="1.3" fill="{c["page"]}"/><circle cx="{cx + 3:.1f}" cy="{y}" r="1.3" fill="{c["page"]}"/>')
        else:
            d.text(a, cx, rows[0] + 7, 23, "hand", "ink", "middle")
            d.rect(round(at) + 0.5, rows[1] - 13.5, round(w), 28, "good" if changed else "line", "fill" if changed else "page", 4)
            d.text(b, cx, rows[1] + 5, 12.5, 560, "good" if changed else "ink", "middle")
        d.path(f"M{cx:.1f} {rows[0] + 16}V{rows[1] - 18}", "good" if changed else "line")
        at += w + gap
    d.path(f"M{left} {rows[0] + 15.5}H{right}", "line")

    # 3: vạch của các đặc trưng đang sáng trên dải 20.000 vị trí
    spot = {f: left + 4 + model.vocab[f] / len(model.vocab) * (right - left - 8) for f in x}
    d.rect(left + 0.5, rows[2] - 15.5, right - left, 32, "ink", "page", 2)
    top = max(x.values())
    for f, v in x.items():
        d.add(f'<rect x="{spot[f]:.1f}" y="{rows[2] - 13}" width="1.4" height="27" fill="{c["ink"]}" fill-opacity="{0.25 + 0.75 * v / top:.2f}"/>')

    # 4: 24 nơron ẩn, nối với những đặc trưng đẩy mạnh nhất
    step = (right - left - 20) / (len(hidden) - 1)
    cell = [left + 10 + i * step for i in range(len(hidden))]
    links = sorted(((push[f][h], f, h) for f in push for h in range(len(hidden)) if hidden[h] > 0), reverse=True)[:60]
    for v, f, h in links:
        d.path(f"M{spot[f]:.1f} {rows[2] + 17}L{cell[h]:.1f} {rows[3] - 10}", "good", 0.5 + 1.5 * v / links[0][0], f' class="wave" stroke-opacity="{0.2 + 0.6 * v / links[0][0]:.2f}"')
    for h, v in enumerate(hidden):
        d.add(f'<circle cx="{cell[h]:.1f}" cy="{rows[3]}" r="9.5" fill="{c["page"]}" stroke="{c["ink"]}"/>'
              f'<circle cx="{cell[h]:.1f}" cy="{rows[3]}" r="9" fill="{c["good"]}" fill-opacity="{v / hidden.max():.2f}"/>')

    # 5: xác suất của ba khía cạnh
    y0, width = rows[4] - 32, 208
    out = model.head.reshape(3, 6, -1)
    for a, name in enumerate(t["aspects"]):
        px, k = left + a * 224, int(score[a])
        pull = out[a, k] * hidden
        for h in np.argsort(-pull)[:6]:
            d.path(f"M{cell[h]:.1f} {rows[3] + 10}L{px + width / 2} {y0}", tone(k), 0.5 + 1.5 * pull[h] / pull.max(), f' class="wave" stroke-opacity="{0.2 + 0.6 * pull[h] / pull.max():.2f}"')
        d.rect(px + 0.5, y0 + 0.5, width, 180, "ink", "page", 4)
        d.text(name, px + 16, y0 + 28, 14, 680)
        d.digit(k, px + 156, y0 + 12, 48, tone(k), 1 + a * 0.5)
        for j, p in enumerate(proba[a]):
            bx, h = px + 16 + j * 30, 84 * p / proba.max()
            d.add(f'<rect x="{bx}" y="{y0 + 144 - h:.1f}" width="24" height="{h:.1f}" fill="{c["level"][j]}" fill-opacity="{1 if j == k else 0.45}"/>')
            d.text(f"{p * 100:.0f}%", bx + 12, y0 + 139 - h, 10, 560 if j == k else 400, "ink" if j == k else "soft", "middle")
            d.text(str(j) if j else t["none"], bx + 12, y0 + 162, 12, 560, "ink" if j == k else "soft", "middle")
        d.path(f"M{px + 12} {y0 + 144.5}H{px + 196}", "ink")
    d.text(t["rule"], left, y0 + 208, 12, 400, "soft")
    d.save(f"review-scorer-pipeline{suffix}{theme}.svg")


def main():
    fonts, model, obs = Fonts(), Predictor(), read_js("observatory.js")
    for suffix, t in (("", VI), (".en", EN)):
        for theme in THEMES:
            cover(fonts, theme, t, suffix, model)
            system(fonts, theme, t, suffix, obs)
            pathway(fonts, theme, t, suffix, model)
    print("Đã vẽ:", " ".join(sorted(p.name for p in FIGURE_DIR.glob("*.svg"))))


if __name__ == "__main__":
    main()
