"""Các tệp của trang web phải khớp với mã Python và khớp với nhau."""

import json
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

from absa.config import OBSERVATORY_APPS, WEB_DIR
from absa.data import load_labeled
from absa.text import normalize
from absa.topics import TOPICS, find_topics

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def read(name):
    s = (WEB_DIR / name).read_text(encoding="utf-8")
    return json.loads(s[s.index("=") + 1 : s.rindex(";")])


def test_topic_rules_are_current():
    web = read("topics.js")
    assert {k: (t["label"], t["rule"]) for k, t in web.items()} == {k: (v, rf"(?<!\S)(?:{p})(?!\S)") for k, (v, p) in TOPICS.items()}


@pytest.mark.skipif(shutil.which("node") is None, reason="cần Node.js")
def test_js_finds_same_topics():
    quotes = read("observatory.js")["quotes"]
    texts = [q[0] for app in quotes.values() for qs in app.values() for q in qs]
    texts += [t for t, *_ in read("quiz.js")["items"]]
    res = subprocess.run(["node", str(ROOT / "tests/topics.js")], input=json.dumps(texts), capture_output=True, text=True, encoding="utf-8")
    assert res.returncode == 0, res.stderr
    assert json.loads(res.stdout) == [find_topics(t) for t in texts]


def test_quiz_is_fair_and_clean():
    from build_observatory import quotable
    from build_quiz import SKIP_FILE, key

    quiz = read("quiz.js")
    texts, stars = [i[0] for i in quiz["items"]], Counter(i[1] for i in quiz["items"])
    assert set(stars) == {1, 2, 3, 4, 5} and min(stars.values()) >= 40
    assert all(quotable(t, normalize(t)) for t in texts)
    assert not {key(t) for t in texts} & set(SKIP_FILE.read_text().split())
    assert not {normalize(t) for t in texts} & set(load_labeled()["norm"])
    assert quiz["cuts"] == sorted(quiz["cuts"]) and {i[2] for i in quiz["items"]} <= set(OBSERVATORY_APPS)


def test_grades_match_scale():
    for app in read("observatory.js")["apps"].values():
        for rows in app["grade"].values():
            assert len(rows) == 9
            assert all(1 <= m <= 5 for m, n in rows if n)
            assert sum(n for _, n in rows[:-1]) == rows[-1][1]


def test_service_worker_caches_every_page():
    listed = set(re.findall(r'"([\w./-]+\.(?:html|js|css|woff2))"', (WEB_DIR / "sw.js").read_text(encoding="utf-8")))
    real = {p.relative_to(WEB_DIR).as_posix() for ext in ("html", "js", "css", "woff2") for p in WEB_DIR.rglob(f"*.{ext}")} - {"sw.js"}
    assert listed == real


def test_pages_link_to_each_other():
    pages = ["index.html", "dai-quan-sat.html", "hoc-ba.html", "do-vui.html"]
    for page in pages:
        html = (WEB_DIR / page).read_text(encoding="utf-8")
        nav = html[html.index('<nav class="top"') : html.index("</nav>")]
        assert all(f'href="{p}"' in nav for p in pages), page
        assert nav.count("aria-current") == 1
        for src in re.findall(r'(?:src|href)="([\w./-]+\.(?:js|css|png|svg|woff2|webmanifest))"', html):
            assert (WEB_DIR / src).exists(), f"{page}: thiếu {src}"


@pytest.mark.parametrize("name", ["README.md", "README.en.md", "reports/MODEL_CARD.md", "reports/DATA_CARD.md"])
def test_documents_point_to_real_files(name):
    text = (ROOT / name).read_text(encoding="utf-8")
    links = re.findall(r'\]\(([^)\s]+)\)|(?:src|srcset)="([^"]+)"', text)
    local = [a or b for a, b in links if not re.match(r"https?:|#", a or b)]
    assert local
    for link in local:
        assert ((ROOT / name).parent / link.split("#")[0]).exists(), link


def test_figures_come_from_the_notebook():
    """Notebook đã chạy hết không lỗi, và mọi hình trong README đều do nó vẽ ra."""
    cells = json.loads((ROOT / "notebooks/Truc_quan_hoa.ipynb").read_text(encoding="utf-8"))["cells"]
    code = [c for c in cells if c["cell_type"] == "code"]
    assert all(c["execution_count"] for c in code)
    assert not [o for c in code for o in c["outputs"] if o["output_type"] == "error"]
    source = "\n".join("".join(c["source"]) for c in code)
    drawn = set(re.findall(r'\b(?:luu|so_do)\("([\w.-]+)"', source))
    used = {name for f in ("README.md", "README.en.md") for name in re.findall(r"reports/figures/([\w.-]+)\.png", (ROOT / f).read_text(encoding="utf-8"))}
    assert used <= drawn
    assert drawn == {p.stem for p in (ROOT / "reports/figures").glob("*.png")}


@pytest.mark.parametrize("name", ["README.md", "README.en.md"])
def test_readme_links_work(name):
    """Ảnh, tệp và mục được nhắc trong README phải tồn tại."""
    text = (ROOT / name).read_text(encoding="utf-8")
    links = re.findall(r'(?:src|srcset|href)="([^"]+)"', text) + re.findall(r"\]\(([^)\s]+)\)", text)
    files = {link.split("#")[0] for link in links if not link.startswith(("http", "#"))} - {""}
    assert not [f for f in files if not (ROOT / f).exists()]
    titles = re.findall(r"^#+ (.+)$", text, re.M)
    anchors = {re.sub(r"[^\w\- ]", "", t.lower()).replace(" ", "-") for t in titles}
    assert {link[1:] for link in links if link.startswith("#")} <= anchors
