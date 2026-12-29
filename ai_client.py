"""AI 呼叫：組出指令、送給 AI，拿回一段文字。只有這個檔案可以 import groq。

真的 AI 與假的 AI 都是「給原文和語氣、回一段文字」的函式，可以互換。
"""
import os
import sys

from config import MODEL, SUGGESTION_COUNT

FAKE_REPLY = """改寫：我從小對電腦充滿好奇，高中時加入資訊社，開始自學程式設計。

進入大學後，我和同學合作完成課堂專題，從中學會溝通與分工，也更確定自己想朝軟體開發的方向前進。
建議：可以補充專題的具體成果。
建議：說明你在團隊中負責的工作。
建議：結尾可以寫出未來的學習計畫。"""


def build_prompt(text, tone):
    """組出給 AI 的指令。"""
    rules = [
        f"請用繁體中文，把下面的自傳或申請動機改寫得更通順，語氣要「{tone}」。",
        "先寫「改寫：」，後面接改寫後的全文，可以分段。",
        f"全文寫完後，再寫 {SUGGESTION_COUNT} 條修改建議，每條一行，每一行都以「建議：」開頭。",
        "不要捏造原文沒有的經歷。",
        "不要使用 Markdown 格式，也不要加上其他說明。",
    ]
    return "\n".join(rules) + f"\n\n原文：\n{text}"


def groq_ask(text, tone):
    """真的 AI：從 .env 或環境變數讀 GROQ_API_KEY。失敗時丟出例外，由應用邏輯處理。"""
    from dotenv import load_dotenv
    from groq import Groq

    load_dotenv()
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        # 只提示開發者；使用者看到的訊息由應用邏輯決定
        print("找不到 GROQ_API_KEY，請依 README 建立 .env", file=sys.stderr)
        raise RuntimeError("missing GROQ_API_KEY")

    client = Groq(api_key=key, timeout=30)
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": build_prompt(text, tone)}],
    )
    return response.choices[0].message.content or ""


def make_fake_ask(reply=FAKE_REPLY):
    """假的 AI：不論輸入什麼都回傳 reply，不連網、不需要 key。"""
    def ask(text, tone):
        return reply
    return ask
