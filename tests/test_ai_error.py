"""AI 失敗與格式錯誤的測試。使用假的 AI，不呼叫 Groq。"""
import service
from ai_client import make_fake_ask

VALID_TEXT = "字" * 50


def test_ai_raises_exception():
    def broken_ask(text, tone):
        raise RuntimeError("fake error")

    result = service.polish(VALID_TEXT, "正式", broken_ask)
    assert result["ok"] is False
    assert result["message"] == "AI 暫時無法回應，請稍後再試。"
    assert result["rewrite"] == ""
    assert result["suggestions"] == []


def test_reply_missing_rewrite_marker():
    result = service.polish(VALID_TEXT, "正式", make_fake_ask("這是一段沒有標記的回覆。"))
    assert result["ok"] is False
    assert result["message"] == "AI 回覆格式不正確，請再試一次。"
    assert result["rewrite"] == ""
    assert result["suggestions"] == []


def test_reply_empty_string():
    result = service.polish(VALID_TEXT, "正式", make_fake_ask(""))
    assert result["ok"] is False
    assert result["message"] == "AI 回覆格式不正確，請再試一次。"
    assert result["rewrite"] == ""
    assert result["suggestions"] == []


def test_reply_only_marker_no_content():
    result = service.polish(VALID_TEXT, "正式", make_fake_ask("改寫：   \n建議：補充成果。"))
    assert result["ok"] is False
    assert result["message"] == "AI 回覆格式不正確，請再試一次。"
    assert result["rewrite"] == ""
    assert result["suggestions"] == []
