import streamlit as st
import requests
import time
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import urllib3

# 忽略 SSL 警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

st.set_page_config(page_title="台股即時行情", layout="wide")

st.title("📈 台股即時行情儀表板")
st.write("數據來源：證交所 MIS 即時行情 API")

# 側邊欄設定
st.sidebar.header("設定")
stock_input = st.sidebar.text_input("輸入股票代碼 (逗號分隔)", "2330,2317,2454,2303,0050")
refresh_rate = st.sidebar.slider("重新整理頻率 (秒)", 5, 60, 10)

def get_realtime_quotes(stock_codes):
    ex_ch_list = [f"tse_{code.strip()}.tw" for code in stock_codes]
    ex_ch_param = "|".join(ex_ch_list)
    timestamp = int(time.time() * 1000)
    url = f"https://mis.twse.com.tw/stock/api/getStockInfo.jsp?ex_ch={ex_ch_param}&json=1&delay=0&_={timestamp}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

    try:
        response = requests.get(url, headers=headers, verify=False)
        data = response.json()
        if 'msgArray' in data:
            return data['msgArray']
        return []
    except Exception as e:
        st.error(f"連線錯誤: {e}")
        return []

# 主要邏輯
codes = stock_input.split(',')
placeholder = st.empty()

while True:
    quotes = get_realtime_quotes(codes)
    
    if quotes:
        df_list = []
        for q in quotes:
            # 處理可能為空的成交價 z
            price = q.get('z', '-')
            if price == '-':
                price = q.get('b', '-').split('_')[0] if q.get('b', '-') != '-' else q.get('a', '-').split('_')[0]
            
            try:
                price = float(price)
                y_close = float(q.get('y', 0))
                change = price - y_close
                change_pct = (change / y_close) * 100 if y_close != 0 else 0
            except:
                price, change, change_pct = 0, 0, 0

            df_list.append({
                "代號": q.get('c'),
                "名稱": q.get('n'),
                "現價": price,
                "昨收": float(q.get('y', 0)),
                "漲跌": change,
                "漲跌幅(%)": round(change_pct, 2),
                "成交量": q.get('v'),
                "更新時間": q.get('t')
            })
        
        df = pd.DataFrame(df_list)
        
        with placeholder.container():
            # 頂部指標卡片 (顯示前四檔)
            cols = st.columns(min(len(df), 4))
            for i, col in enumerate(cols):
                row = df.iloc[i]
                color = "normal" if row['漲跌'] == 0 else "inverse" if row['漲跌'] > 0 else "off"
                col.metric(
                    label=f"{row['名稱']} ({row['代號']})",
                    value=f"{row['現價']}",
                    delta=f"{row['漲跌']} ({row['漲跌幅(%)']}%)",
                    delta_color= "normal" if row['漲跌'] >= 0 else "inverse"
                )

            st.subheader("詳細清單")
            # 格式化表格樣式
            st.dataframe(df.style.map(
                lambda x: 'color: red' if isinstance(x, (int, float)) and x > 0 else ('color: green' if isinstance(x, (int, float)) and x < 0 else ''),
                subset=['漲跌', '漲跌幅(%)']
            ), use_container_width=True)
            
            st.caption(f"最後更新時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    time.sleep(refresh_rate)
    st.rerun()
