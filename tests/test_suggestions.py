"""語氣與建議條數的測試 (roger478460-bot)。使用假的 AI，不需要 key。"""
import pytest

import service
from ai_client import make_fake_ask

TEXT = "字" * 50


@pytest.mark.parametrize("tone", ["不存在的語氣", "", None])
def test_invalid_tone_is_rejected(tone):
    result = service.polish(TEXT, tone, make_fake_ask())
    assert result["ok"] is False
    assert result["message"] == "請選擇語氣。"


@pytest.mark.parametrize("count, expected", [(0, 0), (1, 1), (3, 3), (5, 3)])
def test_keeps_at_most_three_suggestions(count, expected):
    lines = "\n".join(f"建議：第 {i} 條" for i in range(1, count + 1))
    result = service.polish(TEXT, "正式", make_fake_ask(f"改寫：改寫後的內容\n{lines}"))
    assert result["ok"] is True
    assert result["suggestions"] == [f"第 {i} 條" for i in range(1, expected + 1)]
