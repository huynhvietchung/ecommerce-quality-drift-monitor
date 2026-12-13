import os
import time 
from datetime import datetime
import random
import pandas as pd
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
class TGDDReviewCrawler:
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.user_agent = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        )
    def conv_html(self, html:str, product_id:str, product_name:str) -> list[dict]:
        soup = BeautifulSoup(html, "html.parser")
        review_items= soup.select("div[data-comment-id]")
        parsed_reviews = []
        for item in review_items:
            review_id= item.get("data-comment-id", "").strip()
            author_tag= item.select_one("p.gap-10px > span")
            author= author_tag.get_text(strip=True) if author_tag else "Ẩn danh"
            verified_tag= item.select_one("span.text-green-1")
            verified= bool(verified_tag)
            stars= len(item.select("i.icon__row-6-col-1"))
            content_tag= item.find("p", class_="")
            content= content_tag.get_text(strip=True) if content_tag else ""
            time_tag= item.select_one("p.pl-16px")
            review_time= time_tag.get_text(strip=True) if time_tag else ""
            likes= 0
            helpful_div= item.select_one("div.cursor-pointer")
            if helpful_div:
                helpful_text= helpful_div.get_text(strip=True)
                digits= "".join(filter(str.isdigit, helpful_text))
                likes= int(digits) if digits else 0

            parsed_reviews.append({
                "review_id": review_id,
                "product_id": product_id,
                "product_name": product_name,
                "author": author,
                "verified": verified,
                "stars": stars,
                "content": content,
                "review_time": review_time,
                "likes": likes,
                "crawled_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

        return parsed_reviews

    def crawl_product(self, product_id: str, product_name: str, base_url:str, max_pages: int = 10) -> pd.DataFrame:
        all_reviews = []
        seen_ids= set()
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            page = browser.new_page(user_agent=self.user_agent)

            for page_num in range(1, max_pages + 1):
                url = f"{base_url}?page={page_num}"
                print(f"[{product_name}] Đang tải trang {page_num}/{max_pages}...")           
                try:
                    page.goto(url, wait_until="networkidle", timeout=45000)
                    time.sleep(1.5)
                    html = page.content()
                    review= self.conv_html(html, product_id, product_name)
                    new_reviews= [r for r in review if r["review_id"] not in seen_ids]
                    if not new_reviews:
                        print(f"[{product_name}] Không còn bình luận mới, dừng lại.")
                        break
                    for r in new_reviews:
                            seen_ids.add(r["review_id"])
                    all_reviews.extend(new_reviews)
                    print(f"   -> Lấy thêm {len(new_reviews)} bình luận (Tổng: {len(all_reviews)})")
                    time.sleep(random.uniform(1.5, 3.0))
                    
                except Exception as e:
                    print(f"[{product_name}] Lỗi khi tải trang {page_num}: {e}")
                    break
            browser.close()
        return all_reviews
        return pd.DataFrame(all_reviews)
    
if __name__ == "__main__":
    TARGET_PRODUCT_ID = [
        {
            "product_id": "tgdd_a57",
            "product_name": "Samsung Galaxy A57 5G",
            "url": "https://www.thegioididong.com/dtdd/samsung-galaxy-a57-12gb-256gb/danh-gia",
            "max_pages": 10
        },
        {
            "product_id": "tgdd_jf83",
            "product_name": "Quat de ban AVA+ JF83",
            "url": "https://www.thegioididong.com/quat-mini/quat-de-ban-ava-jf83/danh-gia",
            "max_pages": 10
        },
        {
            "product_id": "tgdd_aws11",
            "product_name": "Apple Watch Series 11 GPS 42mm",
            "url": "https://www.thegioididong.com/dong-ho-thong-minh/apple-watch-series-11-42mm-vien-nhom-day-the-thao/danh-gia",
            "max_pages": 10
        }
    ]
    
    crawler = TGDDReviewCrawler(headless=True)
    dataset = []
    
for product in TARGET_PRODUCT_ID:
    reviews=crawler.crawl_product(
        product_id=product["product_id"],
        product_name=product["product_name"],
        base_url=product["url"],
        max_pages=product["max_pages"]
    )
    dataset.extend(reviews)

if dataset:
        df = pd.DataFrame(dataset)
        df = df.drop_duplicates(subset=["review_id"])

        os.makedirs("data/raw", exist_ok=True)
        output_path = "data/raw/tgdd_reviews_raw.csv"
        df.to_csv(output_path, index=False, encoding="utf-8-sig")
        print(f"\nHOÀN TẤT! Đã lưu {len(df)} bình luận vào: {output_path}")
else:
        print("\nKhông thu thập được dữ liệu nào.")
    
    