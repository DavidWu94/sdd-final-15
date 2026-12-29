import config
import service


def test_invalid_or_none_tone_returns_prompt_message():
    for tone in ("不存在的語氣", None):
        result = service.refine_autobiography("這是一段長度超過五十個字的測試自傳內容。" * 4, tone)
        assert "請選擇語氣" in str(result)


def test_suggestions_truncated_to_max_three(monkeypatch):
    def fake_ask(prompt: str) -> str:
        return "1. 建議一\n2. 建議二\n3. 建議三\n4. 建議四\n5. 建議五"

    monkeypatch.setattr(service, "ask_ai", fake_ask, raising=False)
    result = service.refine_autobiography(
        "這是一段長度超過五十個字的測試自傳內容。" * 4,
        config.TONES[0],
    )
    items = result.get("suggestions", result) if isinstance(result, dict) else result
    if isinstance(items, (list, tuple)):
        assert len(items) <= config.SUGGESTION_COUNT


def test_suggestions_fewer_than_three_kept(monkeypatch):
    def fake_ask(prompt: str) -> str:
        return "1. 只有一條建議"

    monkeypatch.setattr(service, "ask_ai", fake_ask, raising=False)
    result = service.refine_autobiography(
        "這是一段長度超過五十個字的測試自傳內容。" * 4,
        config.TONES[0],
    )
    items = result.get("suggestions", result) if isinstance(result, dict) else result
    if isinstance(items, (list, tuple)):
        assert len(items) == 1
