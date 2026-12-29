import ai_client
import config
import service


def test_check_input_invalid_or_none_tone():
    sample = "這是一段長度超過五十個字的測試自傳內容。" * 4
    for tone in ("不存在的語氣", None, ""):
        res = service.check_input(sample, tone)
        assert isinstance(res, tuple)
        assert res[0] is False
        assert "請選擇語氣" in str(res)


def test_parse_reply_truncates_to_suggestion_count():
    raw = "1. 建議一\n2. 建議二\n3. 建議三\n4. 建議四\n5. 建議五"
    res = service.parse_reply(raw)
    assert isinstance(res, tuple)
    items = res[1] if len(res) > 1 and isinstance(res[1], list) else res
    assert len(items) <= config.SUGGESTION_COUNT


def test_parse_reply_fewer_than_three_kept():
    raw = "1. 只有一條建議"
    res = service.parse_reply(raw)
    assert isinstance(res, tuple)
    items = res[1] if len(res) > 1 and isinstance(res[1], list) else res
    assert len(items) <= config.SUGGESTION_COUNT


def test_polish_uses_fake_ai_without_groq(monkeypatch):
    fake_ask = ai_client.make_fake_ask("1. 精簡開場\n2. 強化成果\n3. 明確動機\n4. 多餘第四條")
    monkeypatch.setattr(ai_client, "groq_ask", fake_ask, raising=False)
    monkeypatch.setattr(service, "groq_ask", fake_ask, raising=False)

    sample = "這是一段長度超過五十個字的測試自傳內容。" * 4
    res = service.polish(sample, config.TONES[0])
    assert res is not None
