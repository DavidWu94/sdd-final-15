# AI 自傳修飾小幫手

貼上一段 50–800 字的自傳或申請動機、選擇語氣，系統請 AI 改寫成更通順的版本，並給 3 條修改建議。

## 執行步驟

1. `pip install -r requirements.txt`
2. 複製 `.env.example` 成 `.env`，填入自己的 Groq key（`.env` 不可以 commit）
3. `python app.py`，再用瀏覽器打開畫面上的網址

沒有 key 時可以用假的 AI：`python app.py --fake`

## 分工表

| 成員編號 | 姓名 | 學號 | GitHub 帳號 |
| --- | --- | --- | --- |
| 1（組長） | 吳岱威 | 411300459 | DavidWu94 |
| 2 | 施聿觀 | 411312448 | leo050225 |
| 3 | 陳柏睿 | 411312668 | 74klw |
| 4 | 王冠元 | 411312189 | roger478460-bot |

## 分支命名

N 是成員編號。所有修改都要開分支、發 PR，用 Create a merge commit 合併。

| 任務 | 分支名稱 |
| --- | --- |
| 任務 3：無衝突的修改 | `change-N` |
| 任務 4：加入語氣 | `tone-N` |
| 任務 5：設定 CI | `ci-setup` |
| 任務 6：自己的測試 | `test-N` |

## 系統架構

- `config.py`：設定（語氣清單、字數上下限、建議條數、模型名稱）
- `ai_client.py`：AI 呼叫（讀取 API key、組 prompt、呼叫 Groq、提供假 AI）
- `service.py`：應用邏輯（輸入檢查、字數計算、解析回覆、狀態訊息）
- `app.py`：介面（Gradio 畫面）

## 線上網站（CD）

網址：https://davidwu94.github.io/sdd-final-15/

main 更新後，`.github/workflows/cd.yml` 會先執行測試，通過才產生靜態網站並部署到 GitHub Pages。網站在瀏覽器裡直接執行本 repo 的 `config.py`、`service.py`、`ai_client.py`，所以規則和訊息與本機版相同。

- 示範模式：使用假的 AI，不需要 key
- 使用自己的 Groq key：key 只從瀏覽器直接送到 Groq，不會儲存，也不會進 repo

| 檔案 | 職責 |
| --- | --- |
| `site/` | 靜態網頁的介面 |
| `tools/build_site.py` | 產生靜態網站到 `_site` |
