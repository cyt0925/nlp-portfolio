# NLP Portfolio - 輿情分析與情緒判斷系統

這是一個整合了 **Transformers (BERT)**、**Web Crawler** 與 **LLM (OpenAI)** 的全端 NLP 作品。
旨在展示如何針對不同場景（高隱私/低成本 vs 高複雜度）選擇最適合的技術方案。

## 🚀 功能特色

### 1. 文字情緒判斷 (Hybrid AI)
- **核心技術**：`Hugging Face Transformers` + `Rule-based Engine`
- **模型**：`uer/roberta-base-finetuned-jd-binary-chinese` (針對中文電商評論微調)
- **亮點**：
    - 採用 **Hybrid 架構**：結合深度學習模型與規則引擎。
    - **解決領域偏差 (Domain Mismatch)**：針對模型在非電商領域（如新聞、口語）的誤判（例如：「屠殺」、「淡淡的哀傷」），設計了信心門檻 (Confidence Threshold) 與關鍵字優先機制。
    - **視覺化信心指數**：讓使用者了解模型的判斷確定性。

### 2. PTT 輿情爬蟲
- **核心技術**：`Requests` + `BeautifulSoup`
- **功能**：即時抓取 PTT 八卦版最新文章，分析熱度與標題。
- **亮點**：實作了 cookie 處理以繞過 PTT 的年齡驗證機制。

### 3. 關鍵字統計 & 趨勢分析
- **核心技術**：`Jieba` (斷詞) + `Matplotlib` / `Chart.js`
- **功能**：針對爬取內容進行斷詞，統計熱門關鍵字並繪製趨勢圖。

### 4. AI 客訴分析
- **核心技術**：`OpenAI API (GPT-3.5/4)`
- **功能**：處理複雜的長文本，自動生成摘要、提取標籤並給予回覆建議。

## 🛠️ 安裝與執行

1. **安裝依賴套件**
```bash
pip install -r requirements.txt
```

2. **啟動伺服器**
```bash
python app.py
```

3. **開啟網頁**
瀏覽器輸入：`http://127.0.0.1:5000`

## 📂 專案結構
- `app.py`: Flask 後端核心，處理 API 請求與模型推論。
- `ptt_crawler.py`: 獨立封裝的爬蟲模組。
- `templates/index.html`: 前端介面 (Bootstrap 5)。
- `static/js/main.js`: 前端邏輯與 API 串接。
