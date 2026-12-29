// 靜態網頁的介面：在瀏覽器裡執行 repo 的 service.py、config.py、ai_client.py。
// 檢查輸入、訊息與解析規則都由 service.py 決定，這裡只負責畫面與網路連線。
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";

const GROQ_URL = "https://api.groq.com/openai/v1/chat/completions";
const MODULES = ["config.py", "service.py", "ai_client.py"];
const $ = (id) => document.getElementById(id);
const mode = () => document.querySelector('input[name="mode"]:checked').value;

let api;

async function loadApi() {
  const [python, ...sources] = await Promise.all([
    loadPyodide(),
    ...MODULES.map(async (name) => {
      const response = await fetch(`py/${name}`, { cache: "no-cache" });
      if (!response.ok) throw new Error(`讀取 ${name} 失敗`);
      return response.text();
    }),
  ]);
  MODULES.forEach((name, i) => python.FS.writeFile(name, sources[i]));
  return python.runPython(`
import json
import ai_client, config, service

def _reply_or_raise(reply):
    def ask(text, tone):
        if reply is None:
            raise RuntimeError("AI request failed")
        return reply
    return ask

class Api:
    settings = json.dumps({"title": config.APP_TITLE, "tones": config.TONES,
                           "min": config.MIN_CHARS, "max": config.MAX_CHARS, "model": config.MODEL})
    count = staticmethod(service.count_chars)
    prompt = staticmethod(ai_client.build_prompt)

    @staticmethod
    def valid(text, tone):
        return service.check_input(text, tone) is None

    @staticmethod
    def polish_fake(text, tone):
        return json.dumps(service.polish(text, tone, ai_client.make_fake_ask()))

    @staticmethod
    def polish_reply(text, tone, reply=None):
        return json.dumps(service.polish(text, tone, _reply_or_raise(reply)))

Api
`);
}

// 呼叫 Groq；失敗時回傳 undefined，由 service.py 決定要顯示的訊息
async function askGroq(prompt, model, key) {
  try {
    const response = await fetch(GROQ_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${key}` },
      body: JSON.stringify({ model, messages: [{ role: "user", content: prompt }] }),
      signal: AbortSignal.timeout(30000),
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return (await response.json()).choices[0].message.content ?? "";
  } catch (error) {
    console.error("Groq 呼叫失敗：", error.message);
    return undefined;
  }
}

function show(result) {
  $("message").textContent = result.message;
  $("rewrite").textContent = result.rewrite;
  $("suggestions").replaceChildren(...result.suggestions.map((text) => {
    const item = document.createElement("li");
    item.textContent = text;
    return item;
  }));
}

async function polish(settings) {
  const text = $("text").value;
  const tone = $("tone").value;
  if (mode() === "fake") return JSON.parse(api.polish_fake(text, tone));
  // 輸入不合格時不呼叫 AI
  const reply = api.valid(text, tone)
    ? await askGroq(api.prompt(text, tone), settings.model, $("key").value.trim())
    : undefined;
  return JSON.parse(reply === undefined ? api.polish_reply(text, tone) : api.polish_reply(text, tone, reply));
}

async function start() {
  fetch("deploy_info.json", { cache: "no-cache" })
    .then((response) => response.json())
    .then((info) => { $("version").textContent = `${info.commit.slice(0, 7)}（${info.built_at}）`; })
    .catch(() => {});

  api = await loadApi();
  const settings = JSON.parse(api.settings);
  document.title = settings.title;
  document.querySelector("h1").textContent = settings.title;
  $("guide").textContent = `使用說明：貼上 ${settings.min}–${settings.max} 字的自傳或申請動機，選擇語氣，再按「開始改寫」。`;
  settings.tones.forEach((tone) => $("tone").add(new Option(tone, tone)));

  const updateCount = () => { $("count").textContent = api.count($("text").value); };
  $("text").addEventListener("input", updateCount);
  updateCount();
  document.querySelectorAll('input[name="mode"]').forEach((input) =>
    input.addEventListener("change", () => { $("key-area").hidden = mode() !== "groq"; }));
  $("key-area").hidden = mode() !== "groq";

  const button = $("submit");
  $("form").addEventListener("submit", async (event) => {
    event.preventDefault();
    button.disabled = true;
    button.textContent = "改寫中…";
    try {
      show(await polish(settings));
    } finally {
      button.disabled = false;
      button.textContent = "開始改寫";
    }
  });
  button.disabled = false;
  button.textContent = "開始改寫";
}

start().catch((error) => {
  console.error(error);
  $("guide").textContent = "網頁載入失敗，請確認網路後重新整理。";
  $("submit").textContent = "無法使用";
});
