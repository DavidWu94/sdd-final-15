"""靜態網站的測試：產生的檔案完整，而且使用 repo 目前的程式。"""
import json
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_build_site_contains_pages_and_current_modules(tmp_path):
    build = runpy.run_path(str(ROOT / "tools" / "build_site.py"))["build"]
    output = build(tmp_path / "out")
    for name in ["index.html", "app.js", "style.css"]:
        assert (output / name).is_file()
    for name in ["config.py", "service.py", "ai_client.py"]:
        assert (output / "py" / name).read_bytes() == (ROOT / name).read_bytes()
    assert json.loads((output / "deploy_info.json").read_text(encoding="utf-8"))["commit"]
