"""字數與長度提醒的測試（leo050225）。使用假的 AI，不需要 key。"""
import pytest

import service
from ai_client import make_fake_ask


def polish_message(original, rewrite):
    """用假的 AI 回傳指定的改寫結果，取得成功訊息。"""
    result = service.polish(original, "正式", make_fake_ask(f"改寫：{rewrite}\n建議：補充成果。"))
    assert result["ok"] is True
    return result["message"]


@pytest.mark.parametrize("text, expected", [("", 0), (" \n\t　", 0), ("自 傳\n內　容\n\n", 4)])
def test_count_chars_ignores_whitespace(text, expected):
    assert service.count_chars(text) == expected


def test_exactly_1_5_times_has_no_warning():
    assert polish_message("字" * 50, "改" * 75) == "改寫完成，共 75 字。送出前請再自己讀一遍。"


def test_over_1_5_times_has_warning():
    assert polish_message("字" * 50, "改" * 76) == (
        "改寫完成，共 76 字。改寫後比原文長很多，請確認內容。送出前請再自己讀一遍。"
    )


def test_whitespace_in_rewrite_does_not_trigger_warning():
    assert polish_message("字" * 50, "改 \n" * 75) == "改寫完成，共 75 字。送出前請再自己讀一遍。"
