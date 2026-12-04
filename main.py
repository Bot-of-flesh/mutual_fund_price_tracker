import csv
import httpx
import io
from datetime import datetime, timezone, timedelta
from storage import init_db, save_price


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
        read = f.read()
        return parse_csv(read)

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

def parse_csv(csv_text):
    buff = io.StringIO(csv_text)
    reader = csv.reader(buff)
    next(reader)
    next(reader)
    price_records = []
    for row in reader:
        price_record = {"valuation_date": normalize_valuation_date(row[0]), "price": parse_price(row[1])}
        price_records.append(price_record)
    return price_records

def normalize_valuation_date(date_text):
    parsed_date = datetime.strptime(date_text, "%Y/%m/%d")
    return datetime.strftime(parsed_date, "%Y-%m-%d")

def update_prices(db_path, fund_code, url):
    records = parse_csv(fetch_csv(url))
    counter = 0
    init_db(db_path)
    jst = timezone(timedelta(hours=9))
    now = datetime.now(jst)
    parsed_now = datetime.strftime(now, "%Y-%m-%d %H:%M:%S")
    for record in records:
               
        save_price(db_path,fund_code, record, parsed_now)
        counter += 1
    return counter

def main():
    try:
        two_records = select_latest_two(parse_csv(fetch_csv("https://www.am.mufg.jp/fund_file/setteirai/253425.csv")))
        current_price = two_records["current"]["price"]
        previous_price = two_records["previous"]["price"]
        current_date = two_records["current"]["valuation_date"]
        previous_date = two_records["previous"]["valuation_date"]
        diff = calculate_diff(previous_price, current_price)
        change_rate = calculate_change_rate(diff, previous_price)
        print(f"前回：{previous_date} {previous_price}\n今回：{current_date} {current_price}\n差額：{diff}円\n変化率：{change_rate}%")
    except httpx.HTTPStatusError as exc:
        print(f"HTTPステータスエラー: {exc.response.status_code} ({exc.request.url})")
    except httpx.RequestError as exc:
        print(f"リクエストエラー（タイムアウト・接続失敗など）: {exc}")
    except ValueError as e:
        print(f"入力エラー：{e}")


if __name__ == "__main__":
    main()




