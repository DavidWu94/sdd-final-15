"""第一個基本測試。每位組員的測試請寫在自己的檔案。使用假的 AI，不需要 key。"""
import service
from ai_client import make_fake_ask


def test_polish_success():
    result = service.polish("字" * 50, "正式", make_fake_ask())
    assert result["ok"] is True
    assert result["message"].startswith("改寫完成，共 ")
    assert result["rewrite"]
    assert len(result["suggestions"]) == 3
