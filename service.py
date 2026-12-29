"""應用邏輯：檢查輸入、計算字數、整理 AI 回覆、決定訊息。

不 import groq、不 import gradio；AI 函式（ask）由外面傳進來。
"""
import re

from config import LONG_RATIO, MAX_CHARS, MIN_CHARS, SUGGESTION_COUNT, TONES

# 除了「改寫：」「建議：」，也接受半形冒號、粗體、編號等 AI 常見的寫法
_REWRITE = re.compile(r"改寫[ *]*[:：][ *]*")
_SUGGESTION = re.compile(r"^[\s*#>\-\d.、]*建議[ *]*\d*[ *]*[:：][ *]*(.*?)[\s*]*$", re.MULTILINE)


def _result(ok, message, rewrite="", suggestions=None):
    return {"ok": ok, "message": message, "rewrite": rewrite, "suggestions": suggestions or []}


def count_chars(text):
    """字數，不算空白和換行。"""
    return len("".join(text.split()))


def check_input(text, tone):
    """輸入有問題就回傳錯誤訊息，沒問題回傳 None。"""
    length = count_chars(text or "")
    if length == 0:
        return "請先貼上自傳內容。"
    if length < MIN_CHARS:
        return f"內容太短，請至少寫 {MIN_CHARS} 字。"
    if length > MAX_CHARS:
        return f"內容太長，請在 {MAX_CHARS} 字以內。"
    if tone not in TONES:
        return "請選擇語氣。"
    return None


def parse_reply(reply):
    """把 AI 的回覆整理成（改寫結果, 建議清單）；找不到改寫結果時，改寫結果是空字串。"""
    start = _REWRITE.search(reply or "")
    if not start:
        return "", []
    body = reply[start.end():]
    first = _SUGGESTION.search(body)
    rewrite = body[:first.start()] if first else body
    suggestions = [s for s in _SUGGESTION.findall(body) if s]
    return rewrite.strip(), suggestions[:SUGGESTION_COUNT]


def success_message(original, rewrite):
    """改寫成功時的訊息；改寫後長很多時多一句提醒。"""
    length = count_chars(rewrite)
    message = f"改寫完成，共 {length} 字。"
    if length > count_chars(original) * LONG_RATIO:
        message += "改寫後比原文長很多，請確認內容。"
    return message + "送出前請再自己讀一遍。"


def polish(text, tone, ask):
    """整個流程的入口，回傳 {"ok", "message", "rewrite", "suggestions"}。"""
    error = check_input(text, tone)
    if error:
        return _result(False, error)
    try:
        reply = ask(text, tone)
    except Exception:
        return _result(False, "AI 暫時無法回應，請稍後再試。")
    rewrite, suggestions = parse_reply(reply)
    if not rewrite:
        return _result(False, "AI 回覆格式不正確，請再試一次。")
    return _result(True, success_message(text, rewrite), rewrite, suggestions)
