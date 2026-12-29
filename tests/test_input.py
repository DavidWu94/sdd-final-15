"""輸入檢查的測試（DavidWu94）：空白原文與字數上下限。使用假的 AI，不需要 key。"""
import pytest

import service
from ai_client import make_fake_ask


@pytest.mark.parametrize("text", ["", "   ", "\n\t　", None])
def test_blank_text_is_rejected(text):
    result = service.polish(text, "正式", make_fake_ask())
    assert result["ok"] is False
    assert result["message"] == "請先貼上自傳內容。"


def test_49_chars_is_too_short():
    result = service.polish("字" * 49, "正式", make_fake_ask())
    assert result["ok"] is False
    assert result["message"] == "內容太短，請至少寫 50 字。"


def test_whitespace_does_not_count_towards_minimum():
    result = service.polish("字 \n" * 49, "正式", make_fake_ask())
    assert result["message"] == "內容太短，請至少寫 50 字。"


@pytest.mark.parametrize("length", [50, 800])
def test_length_limits_are_accepted(length):
    result = service.polish("字" * length, "正式", make_fake_ask())
    assert result["ok"] is True


def test_801_chars_is_too_long():
    result = service.polish("字" * 801, "正式", make_fake_ask())
    assert result["ok"] is False
    assert result["message"] == "內容太長，請在 800 字以內。"


def test_ai_is_not_called_when_input_is_invalid():
    calls = []
    service.polish("", "正式", lambda text, tone: calls.append(text))
    assert calls == []
