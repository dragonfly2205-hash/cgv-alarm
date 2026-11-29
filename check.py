import os
import requests
from datetime import datetime, timedelta
from playwright.sync_api import sync_playwright

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

THEATER_CODE = "0058"       # CGV 대구
TARGET_MOVIE = ["둠스데이" , "헥스" , "듄"  ] # 검색할 영화 키워드
DAYS_TO_CHECK = 14          # 오늘부터 14일 뒤까지 확인

# 특별관 판별 키워드 (이 중 하나라도 포함되면 알림 발송)
SPECIAL_FORMATS = ["IMAX", "4DX", "SCREENX", "ULTRA", "DOLBY", "ATMOS", "특별관"]

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    requests.post(url, data={"chat_id": CHAT_ID, "text": message}, timeout=10)

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = context.new_page()

        for i in range(DAYS_TO_CHECK):
            target_date = (datetime.now() + timedelta(days=i)).strftime("%Y%m%d")
            url = f"http://www.cgv.co.kr/common/showtimes/iframeTheater.aspx?areacode=11&theatercode={THEATER_CODE}&date={target_date}"
            
            try:
                page.goto(url, timeout=15000)
                page.wait_for_timeout(1500)
                
                # 영화별 블록 전체를 가져옴
                movie_blocks = page.locator(".col-times").all()
                
                for block in movie_blocks:
                    title = block.locator(".info-movie > a > strong").inner_text()
                    
                    if TARGET_MOVIE in title.replace(" ", ""):
                        # 해당 영화의 상영관 포맷 정보(예: IMAX, 4DX, 2D 등) 추출
                        hall_infos = block.locator(".type-hall .info-hall").all_inner_texts()
                        
                        for hall in hall_infos:
                            hall_upper = hall.upper().replace(" ", "")
                            # 특별관 키워드가 포함되어 있는지 확인
                            matched_formats = [fmt for fmt in SPECIAL_FORMATS if fmt in hall_upper]
                            
                            if matched_formats:
                                formatted_date = f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}"
                                format_name = ", ".join(matched_formats)
                                msg = (
                                    f"🚨 [CGV 대구 특별관 예매 오픈!] 🚨\n\n"
                                    f"영화: {title.strip()}\n"
                                    f"상영관: {format_name}\n"
                                    f"날짜: {formatted_date}\n\n"
                                    f"지금 바로 CGV 앱에서 예매하세요!"
                                )
                                send_telegram(msg)
                                browser.close()
                                return
            except Exception as e:
                print(f"오류: {e}")

        browser.close()

if __name__ == "__main__":
    run()
