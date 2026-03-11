import requests
import time
import json
from datetime import datetime

def get_realtime_quotes(stock_codes):
    """
    獲取台股即時股價 (TWSE MIS API)
    :param stock_codes: 股票代號列表, e.g., ['2330', '2317']
    """
    # 建立 ex_ch 指令, 例如: tse_2330.tw|otc_6547.tw
    # 這裡我們需要區分 上市(tse) 或 上櫃(otc)
    # 本範例預設搜尋上市股，若要更全面需先判定。
    ex_ch_list = [f"tse_{code}.tw" for code in stock_codes]
    ex_ch_param = "|".join(ex_ch_list)
    
    # 建立請求 URL (帶上 timestamp 避免快取)
    timestamp = int(time.time() * 1000)
    url = f"https://mis.twse.com.tw/stock/api/getStockInfo.jsp?ex_ch={ex_ch_param}&json=1&delay=0&_={timestamp}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }

    try:
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        response = requests.get(url, headers=headers, verify=False)
        if response.status_code != 200:
            print(f"Error fetching data: HTTP {response.status_code}")
            return

        data = response.json()
        if 'msgArray' not in data or not data['msgArray']:
            print("No data found or symbols are incorrect.")
            return

        print("-" * 60)
        print(f"{'代號':<6} {'名稱':<10} {'現價':<8} {'漲跌':<8} {'成交量':<8} {'時間'}")
        print("-" * 60)

        for stock in data['msgArray']:
            # c: 代號, n: 名稱, z: 最近成交價, a: 賣出價, b: 買進價, y: 昨收價, v: 累積成交量, t: 時間
            code = stock.get('c', 'N/A')
            name = stock.get('n', 'N/A')
            
            # z 有時會是 '-'，這時抓買進或賣出價的中間值或最新價格
            current_price = stock.get('z', '-')
            if current_price == '-':
                # 取買進價
                current_price = stock.get('b', '-').split('_')[0] if stock.get('b', '-') != '-' else stock.get('a', '-').split('_')[0]

            yesterday_close = stock.get('y', '0')
            volume = stock.get('v', 'N/A')
            time_str = stock.get('t', 'N/A')

            # 計算漲跌
            try:
                change = float(current_price) - float(yesterday_close)
                change_str = f"{change:+.2f}"
            except (ValueError, TypeError):
                change_str = "N/A"

            print(f"{code:<6} {name:<10} {current_price:<8} {change_str:<8} {volume:<8} {time_str}")

        print("-" * 60)

    except Exception as e:
        print(f"Connection error: {e}")

if __name__ == "__main__":
    # 使用者可以自定義想要追蹤的股票清單
    target_stocks = ['2330', '2317', '2454', '2303']
    print(f"正在抓取台股即時數據... ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})")
    get_realtime_quotes(target_stocks)
