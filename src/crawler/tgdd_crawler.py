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

    def crawl_product(self, product_id: str, product_name: str, base_url: str, max_pages: int = 10) -> list[dict]:
        all_reviews = []
        seen_ids = set()
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            page = browser.new_page(user_agent=self.user_agent)

            try:
                print(f"[{product_name}] Đang mở trang đánh giá...")
                page.goto(base_url, wait_until="networkidle", timeout=45000)
                time.sleep(2.0)

                for page_num in range(1, max_pages + 1):
                    print(f"[{product_name}] Đang xử lý trang {page_num}/{max_pages}...")
                    if page_num > 1:
                        next_btn = page.locator("div.mt-16px button:text-is('»')")
            
                        if next_btn.count() == 0 or "hidden" in (next_btn.first.get_attribute("class") or ""):
                            print(f"[{product_name}] Đã đến trang cuối cùng.")
                            break
                            
                        next_btn.first.scroll_into_view_if_needed()
                        next_btn.first.click()
                        time.sleep(random.uniform(2.0, 3.0)) 

                    html = page.content()
                    reviews = self.conv_html(html, product_id, product_name)
                    new_reviews = [r for r in reviews if r["review_id"] not in seen_ids]

                    if not new_reviews:
                        print(f"[{product_name}] Không còn bình luận mới, dừng lại.")
                        break

                    for r in new_reviews:
                        seen_ids.add(r["review_id"])
                    all_reviews.extend(new_reviews)
                    print(f"   -> Lấy thêm {len(new_reviews)} bình luận (Tổng: {len(all_reviews)})")

            except Exception as e:
                print(f"[{product_name}] Lỗi khi thu thập dữ liệu: {e}")
            finally:
                browser.close()

        return all_reviews
    
if __name__ == "__main__":
    TARGET_PRODUCT_ID = [
        {
            "product_id": "tgdd_ip18pm",
            "product_name": "iPhone 18 Pro Max",
            "url": "https://www.thegioididong.com/dtdd/iphone-18-pro-max/danh-gia",
            "max_pages": 50
        },
        {
            "product_id": "tgdd_ip17pm",
            "product_name": "iPhone 17 Pro Max",
            "url": "https://www.thegioididong.com/dtdd/iphone-17-pro-max/danh-gia",
            "max_pages": 50
        },
        {
            "product_id": "tgdd_ip16",
            "product_name": "iPhone 16",
            "url": "https://www.thegioididong.com/dtdd/iphone-16/danh-gia",
            "max_pages": 50
        },
        {
            "product_id": "tgdd_ip15",
            "product_name": "iPhone 15",
            "url": "https://www.thegioididong.com/dtdd/iphone-15/danh-gia",
            "max_pages": 50
        },
        {
            "product_id": "tgdd_ip14",
            "product_name": "iPhone 14",
            "url": "https://www.thegioididong.com/dtdd/iphone-14/danh-gia",
            "max_pages": 50
        },        
        {
            "product_id": "tgdd_ip13",
            "product_name": "iPhone 13",
            "url": "https://www.thegioididong.com/dtdd/iphone-13/danh-gia",
            "max_pages": 50
        },
        {
            "product_id": "tgdd_sac_du_phong_polymer_20000mah_10_5w_ava_plus_q7",
            "product_name": "sac dự phòng polymer 20000mah 10.5w ava plus q7",
            "url": "https://www.thegioididong.com/sac-dtdd/pin-sac-du-phong-polymer-20000mah-10-5w-ava-plus-q7/danh-gia",
            "max_pages": 50
        },
        {
            "product_id": "tgdd_sac_du_phong_polymer_10000mah_ava_ds808a",
            "product_name": "sac dự phòng polymer 10000mah ava ds808a",
            "url": "https://www.thegioididong.com/sac-dtdd/pin-sac-du-phong-polymer-10000mah-ava-ds808a/danh-gia",
            "max_pages": 50
        },       
        {
            "product_id": "tgdd_pin_sac_du_phong_polymer_10000mah_type_c_15w_ava_jp399",
            "product_name": "pin sạc dự phòng polymer 10000mah type c 15w ava jp399",
            "url": "https://www.thegioididong.com/sac-dtdd/pin-sac-du-phong-polymer-10000mah-type-c-15w-ava-jp399/danh-gia",
            "max_pages": 50
        },
        {
            "product_id": "tgdd_pin_sac_du_phong_polymer_10000mah_type_c_15w_ava_ds608a",
            "product_name": "pin sạc dự phòng polymer 10000mah type c 15w ava ds608a",
            "url": "https://www.thegioididong.com/sac-dtdd/pin-sac-du-phong-10000mah-type-c-15w-ava-ds608a/danh-gia",
            "max_pages": 50
        },
        {
            "product_id": "tgdd_tai_nghe_bluetooth_true_wireless_xiaomi_redmi_buds_6_play",
            "product_name": "tai nghe bluetooth true wireless xiaomi redmi buds 6 play",
            "url": "https://www.thegioididong.com/tai-nghe/tai-nghe-bluetooth-true-wireless-xiaomi-redmi-buds-6-play/danh-gia",
            "max_pages": 50
        },        
        {
            "product_id": "tgdd_tai_nghe_bluetooth_true_wireless_ava_go_f25",
            "product_name": "tai nghe bluetooth true wireless ava go f25",
            "url": "https://www.thegioididong.com/tai-nghe/tai-nghe-bluetooth-true-wireless-ava-go-f25/danh-gia",
            "max_pages": 50
        },       
        {
            "product_id": "tgdd_tai_nghe_bluetooth_true_wireless_ava_freego_pt52",
            "product_name": "tai nghe bluetooth true wireless ava freego pt52",
            "url": "https://www.thegioididong.com/tai-nghe/tai-nghe-bluetooth-true-wireless-ava-freego-pt52/danh-gia",
            "max_pages": 50
        },        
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
    
    