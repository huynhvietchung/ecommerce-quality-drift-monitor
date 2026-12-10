from playwright.sync_api import sync_playwright
from datetime import datetime

# Thay bằng link sản phẩm đầy đủ bạn vừa mở trên Chrome
page_url = "https://tiki.vn/tai-nghe-bluetooth-khong-day-p275195798.html"
reviews_collected = []

with sync_playwright() as p:
    # Kết nối thẳng vào trình duyệt Chrome thật đang mở
    browser = p.chromium.connect_over_cdp("http://localhost:9222")
    context = browser.contexts[0]
    page = context.pages[0]

    def handle_response(response):
        if "api/v2/reviews" in response.url and response.status == 200:
            try:
                data = response.json().get("data", [])
                if data:
                    reviews_collected.extend(data)
                    print(f"--> Đã hứng được {len(data)} bình luận!")
            except Exception:
                pass

    page.on("response", handle_response)
    page.goto(page_url, wait_until="domcontentloaded")
    page.wait_for_timeout(3000)

    for _ in range(5):
        page.mouse.wheel(0, 1200)
        page.wait_for_timeout(1500)

    print(f"\nTổng cộng thu được: {len(reviews_collected)} đánh giá")
    for rev in reviews_collected[:5]:
        date_str = datetime.fromtimestamp(rev["created_at"]).strftime("%Y-%m-%d")
        content = rev.get("content", "").replace("\n", " ")
        print(f"- [{rev['rating']} sao | {date_str}]: {content[:80]}...")