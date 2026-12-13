from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import pandas as pd

url = "https://vnexpress.net/"
with sync_playwright() as p:
    browser= p.chromium.launch(headless=True)
    page=browser.new_page()
    page.goto(url, wait_until="domcontentloaded", timeout=45000)
    html=page.content()
    browser.close()
soup= BeautifulSoup(html, "html.parser")
new_list=[]
articles = soup.select("article.item-news")
for item in articles[:10]:
    title_tag=item.select_one("h3.title-news a")
    title= title_tag.get_text(strip=True) if title_tag else ""
    link= title_tag.get("href", "") if title_tag else ""
    desc_tag = item.select_one("p.description")
    description= desc_tag.get_text(strip=True) if desc_tag else ""
    new_list.append({
        "title": title,
        "link": link,
        "description": description
    })
    
df= pd.DataFrame(new_list)
df.to_csv("test syntax/vnexpress_news.csv", index=False, encoding="utf-8-sig")