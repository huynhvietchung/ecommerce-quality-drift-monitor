from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

url = "https://vnexpress.net/"
with sync_playwright() as p:
    browser= p.chromium.launch(headless=True)
    page=browser.new_page()
    page.goto(url, wait_until="domcontentloaded", timeout=45000)
    html=page.content()
    browser.close()
soup= BeautifulSoup(html, "html.parser")
articles= soup.select("article.item-news")
print("Số bài tìm thấy:", len(articles))
for item in articles[:5]:
    title_tag = item.select_one("h3.title-news")
    print(title_tag.get_text(strip=True))