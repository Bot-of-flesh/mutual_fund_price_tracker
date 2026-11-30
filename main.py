import csv
import httpx


def parse_price(price_text):
    try:
        return int(price_text)
    except ValueError:
        raise ValueError("値が空か整数以外が入力されています")

def calculate_diff(previous_price, current_price):
    return current_price - previous_price

def calculate_change_rate(diff, previous_price):
    if previous_price <= 0:
        raise ValueError("値がゼロ以下")
    return diff / previous_price * 100
    
def load_prices(path):    
    with open(path, encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)
        next(reader)
        price_records = []
        for row in reader:
            price_record = {"valuation_date": row[0], "price": parse_price(row[1])}
            price_records.append(price_record)
        return price_records

def select_latest_two(prices):
    if len(prices) < 2:
        raise ValueError("データが2件未満です")
    sorted_by_date = sorted(prices, key=lambda x:x["valuation_date"], reverse=True)[:2]
    current, previous = sorted_by_date
    price_record = {
        "previous": previous,
        "current": current,
    }
    return price_record

def fetch_csv(url):
        response = httpx.get(url, timeout=10)
        response.raise_for_status()
        text = response.content.decode("cp932")
        return text
    

# fund_name = "eMAXIS Slim 全世界株式（オール・カントリー）"
# valuation_date = "2026/11/27"
# previous_price_text = "100" 
# current_price_text = "110"


# try:
#     previous_price = parse_price(previous_price_text)
#     current_price = parse_price(current_price_text)
#     diff = calculate_diff(previous_price, current_price)    
#     change_rate = calculate_change_rate(diff, previous_price)
#     print(fund_name, valuation_date, current_price, diff, change_rate)
# except ValueError as e:
#     print(f"入力エラー：{e}")



# try:
#     prices = load_prices("data/sample_prices.csv")
#     latest_two = select_latest_two(prices)
#     previous_price = latest_two["previous"]["price"]
#     current_price = latest_two["current"]["price"]
#     diff = calculate_diff(previous_price, current_price)
#     change_rate = calculate_change_rate(diff, previous_price)
#     print(f"前回：{latest_two['previous']['valuation_date']}、{previous_price}")
#     print(f"今回：{latest_two['current']['valuation_date']}、{current_price}")
#     print(f"差額：{diff}円")
#     print(f"変化率：約{round(change_rate, 2)}%")
# except ValueError as e:
#     print(f"入力エラー：{e}")

try:
    data = fetch_csv("https://www.am.mufg.jp/fund_file/setteirai/253425.csv")
    print(f"文字数{len(data)}", data.splitlines()[:3])
except httpx.HTTPStatusError as exc:
    print(f"HTTPステータスエラー: {exc.response.status_code} ({exc.request.url})")
except httpx.RequestError as exc:
    print(f"リクエストエラー（タイムアウト・接続失敗など）: {exc}")





