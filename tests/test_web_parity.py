"""Mô hình chạy trong trình duyệt phải cho cùng kết quả với Python."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from absa.text import TEENCODE

ROOT = Path(__file__).resolve().parents[1]


def test_teencode_table_matches():
    js = (ROOT / "docs/model.js").read_text(encoding="utf-8")
    table = re.search(r"/\*TEENCODE\*/(.*?)/\*END\*/", js, re.S).group(1)
    assert json.loads(table) == TEENCODE


@pytest.mark.skipif(shutil.which("node") is None, reason="cần Node.js")
def test_js_matches_python():
    res = subprocess.run(["node", str(ROOT / "tests/parity.js")], capture_output=True, text=True, encoding="utf-8")
    assert res.returncode == 0, res.stdout + res.stderr
