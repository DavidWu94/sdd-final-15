"""介面：Gradio 畫面，把輸入交給應用邏輯，再把結果顯示出來。

執行：python app.py；沒有 key 時用假的 AI：python app.py --fake
"""
import sys

import gradio as gr

import service
from ai_client import groq_ask, make_fake_ask
from config import APP_TITLE, MAX_CHARS, MIN_CHARS, TONES


def build_demo(ask):
    def on_click(text, tone):
        result = service.polish(text, tone, ask)
        suggestions = "\n".join(f"{i}. {s}" for i, s in enumerate(result["suggestions"], start=1))
        return result["message"], result["rewrite"], suggestions

    with gr.Blocks(title=APP_TITLE) as demo:
        gr.Markdown(f"使用說明：貼上 {MIN_CHARS}–{MAX_CHARS} 字的自傳或申請動機，選擇語氣，再按「開始改寫」。")
        gr.Markdown(f"# {APP_TITLE}")
        text = gr.Textbox(
            label="原文", lines=8, placeholder=f"請貼上自傳或申請動機，{MIN_CHARS}–{MAX_CHARS} 字"
        )
        tone = gr.Dropdown(choices=TONES, value=None, label="語氣")
        button = gr.Button("開始改寫", variant="primary")
        message = gr.Textbox(label="訊息", interactive=False)
        rewrite = gr.Textbox(label="改寫結果", lines=8, interactive=False)
        suggestions = gr.Textbox(label="修改建議", lines=3, interactive=False)
        button.click(on_click, inputs=[text, tone], outputs=[message, rewrite, suggestions])
    return demo


if __name__ == "__main__":
    build_demo(make_fake_ask() if "--fake" in sys.argv else groq_ask).launch()
