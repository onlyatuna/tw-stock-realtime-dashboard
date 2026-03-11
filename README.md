# 🇹🇼 台股即時行情儀表板 (TW Stock Real-time Dashboard)

這是一個使用 Python 與 Streamlit 開發的台股即時行情監控工具。

## 🌟 特點
- **即時數據**：直接抓取證交所 (TWSE) MIS 即時行情 API。
- **動態更新**：可自定義股票代號與更新頻率。
- **資料可視化**：簡潔的 Dashboard 介面，清楚顯示漲跌幅與關鍵指標。

## 🚀 部署到 Streamlit Cloud
1. 將此專案推送到您的 GitHub 儲存庫。
2. 登錄 [Streamlit Cloud](https://share.streamlit.io/)。
3. 點擊 "New app" 並選擇您的 GitHub 儲存庫。
4. 設定主文件為 `app.py`。
5. 點擊 "Deploy" 即可完成部署！

## 🛠️ 本地開發
如果您想在本地運行它：
```bash
# 建立虛擬環境
python -m venv .venv
# 啟動虛擬環境 (Windows)
.\.venv\Scripts\activate
# 安裝套件
pip install -r requirements.txt
# 執行應用程式
streamlit run app.py
```
