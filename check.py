import os
import requests
from datetime import datetime
from playwright.sync_api import sync_playwright

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    res = requests.post(url, data={"chat_id": CHAT_ID, "text": message}, timeout=10)
    print("텔레그램 응답:", res.status_code, res.text)

def run():
    today = datetime.now().strftime("%Y%m%d")
    url = f"http://www.cgv.co.kr/common/showtimes/iframeTheater.aspx?areacode=11&theatercode=0058&date={today}"
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, timeout=15000)
        page.wait_for_timeout(2000)
        
        titles = page.locator(".info-movie > a > strong").all_inner_texts()
        browser.close()

    if titles:
        movie_list = ", ".join([t.strip() for t in titles])
        send_telegram(f"✅ CGV 접속 성공! 오늘 상영작:\n{movie_list}")
    else:
        send_telegram("⚠️ 텔레그램은 정상인데 CGV 시간표가 비어있습니다. (해외 IP 차단 또는 주소 변경)")

if __name__ == "__main__":
    run()
