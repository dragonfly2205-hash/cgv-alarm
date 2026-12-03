import os
import requests
from datetime import datetime, timezone, timedelta
from playwright.sync_api import sync_playwright

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": message}, timeout=10)

def run():
    # 한국 시간(KST) 기준 오늘 날짜 계산
    kst = timezone(timedelta(hours=9))
    today = datetime.now(kst).strftime("%Y%m%d")
    
    # PC 대신 모바일 CGV 극장 시간표 URL 사용
    url = f"https://m.cgv.co.kr/WebAPP/Reservation/schedule.aspx?tc=0058&ymd={today}"
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # 모바일 아이폰 환경으로 위장
        context = browser.new_context(
            user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
            viewport={"width": 390, "height": 844}
        )
        page = context.new_page()
        page.goto(url, timeout=20000)
        page.wait_for_timeout(3000)
        
        # 모바일 페이지 내 영화 제목 추출 (여러 선택자 동시 탐색)
        titles = page.locator(".tit, .movie_name, strong.name, .schedule_list .title").all_inner_texts()
        body_text = page.locator("body").inner_text()[:300] # 차단 여부 확인용 앞부분 텍스트
        browser.close()

    clean_titles = list(dict.fromkeys([t.strip() for t in titles if t.strip()]))
    
    if clean_titles:
        movie_list = "\n".join(clean_titles[:15])
        send_telegram(f"✅ 모바일 CGV 접속 성공!\n\n{movie_list}")
    else:
        send_telegram(f"⚠️ 모바일도 비어있음. 화면 내용:\n{body_text}")

if __name__ == "__main__":
    run()
