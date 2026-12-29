"""產生靜態網站到 _site：複製 site 的網頁，以及瀏覽器要執行的 Python 檔。

執行：python tools/build_site.py
"""
import json
import os
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULES = ["config.py", "service.py", "ai_client.py"]


def build(output=ROOT / "_site"):
    output = Path(output)
    if output.exists():
        shutil.rmtree(output)
    shutil.copytree(ROOT / "site", output)
    (output / "py").mkdir()
    for name in MODULES:
        shutil.copy(ROOT / name, output / "py" / name)
    taipei = timezone(timedelta(hours=8))
    info = {
        "commit": os.environ.get("COMMIT_SHA") or "本機",
        "built_at": datetime.now(taipei).strftime("%Y-%m-%d %H:%M"),
    }
    (output / "deploy_info.json").write_text(json.dumps(info, ensure_ascii=False), encoding="utf-8")
    return output


if __name__ == "__main__":
    print(f"網站已產生：{build()}")
