import os
import time
import random
from datetime import datetime
import pandas as pd
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright


class TGDDReviewCrawler:
    """
    Bộ thu thập đánh giá khách hàng từ Thế Giới Di Động (giao diện Tailwind CSS)
    phục vụ hệ thống giám sát biến động chất lượng sản phẩm.
    """

    def __init__(self, headless: bool = True):
        self.headless = headless
        self.user_agent = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        )

    def _parse_html(self, html: str, product_id: str, product_name: str) -> list[dict]:
        """Bóc tách danh sách bình luận từ chuỗi HTML của 1 trang."""
        soup = BeautifulSoup(html, "html.parser")
        
        # Chọn tất cả thẻ <div> có thuộc tính data-comment-id
        review_items = soup.select("div[data-comment-id]")
        parsed_reviews = []

        for item in review_items:
            # 1. Mã bình luận duy nhất từ thuộc tính data-comment-id
            review_id = item.get("data-comment-id", "").strip()

            # 2. Tên người đánh giá: thẻ <span> đầu tiên trong <p class="gap-10px flex">
            author_tag = item.select_one("p.gap-10px > span")
            author = author_tag.get_text(strip=True) if author_tag else "Ẩn danh"

            # 3. Trạng thái xác thực đã mua hàng (ví dụ: "Đã mua tại ĐMX", "Đã mua tại TGDĐ")
            verified_tag = item.select_one("span.text-green-1")
            verified_purchase = verified_tag.get_text(strip=True) if verified_tag else ""

            # 4. Số sao: đếm số icon sao vàng (class="icon__row-6-col-1")
            stars = len(item.select("i.icon__row-6-col-1"))

            # 5. Nội dung bình luận: thẻ <p> có thuộc tính class rỗng (class="")
            content_tag = item.find("p", class_="")
            content = content_tag.get_text(strip=True) if content_tag else ""

            # 6. Thời gian sử dụng / đăng bài (thẻ <p> có class chứa "pl-16px")
            time_tag = item.select_one("p.pl-16px")
            review_time = time_tag.get_text(strip=True) if time_tag else ""

            # 7. Số lượt bấm "Hữu ích"
            likes = 0
            helpful_div = item.select_one("div.cursor-pointer")
            if helpful_div:
                helpful_text = helpful_div.get_text(strip=True)
                digits = "".join(filter(str.isdigit, helpful_text))
                likes = int(digits) if digits else 0

            # Bỏ qua nếu bình luận không có chữ và không có sao
            if not content and stars == 0:
                continue

            parsed_reviews.append({
                "review_id": review_id,
                "product_id": product_id,
                "product_name": product_name,
                "author": author,
                "verified_purchase": verified_purchase,
                "rating": stars,
                "content": content,
                "review_time_raw": review_time,
                "likes": likes,
                "crawled_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

        return parsed_reviews

    def crawl_product(self, product_id: str, product_name: str, base_url: str, max_pages: int = 10) -> list[dict]:
        """Thu thập đánh giá của 1 sản phẩm qua nhiều trang (?page=1, 2, ...)."""
        all_reviews = []
        seen_ids = set()  # Tập hợp lưu các review_id đã lấy để phát hiện khi web lặp lại trang cuối

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            context = browser.new_context(user_agent=self.user_agent, locale="vi-VN")
            page = context.new_page()

            for page_num in range(1, max_pages + 1):
                target_url = f"{base_url}?page={page_num}"
                print(f"[{product_name}] Đang tải trang {page_num}/{max_pages}...")

                try:
                    page.goto(target_url, wait_until="networkidle", timeout=45000)
                    time.sleep(1.5)

                    html = page.content()
                    page_reviews = self._parse_html(html, product_id, product_name)

                    # Lọc ra những bình luận thực sự mới (chưa từng thấy ở các trang trước)
                    new_reviews = [r for r in page_reviews if r["review_id"] not in seen_ids]

                    # Nếu không có bình luận mới nào -> đã hết trang đánh giá của sản phẩm
                    if not new_reviews:
                        print(f"[{product_name}] Không còn bình luận mới tại trang {page_num}. Dừng.")
                        break

                    for r in new_reviews:
                        seen_ids.add(r["review_id"])
                    all_reviews.extend(new_reviews)

                    print(f"   -> Thêm {len(new_reviews)} bình luận mới (Tổng cộng: {len(all_reviews)})")

                    # Nghỉ ngẫu nhiên để tránh gửi request quá dồn dập
                    time.sleep(random.uniform(1.5, 3.0))

                except Exception as e:
                    print(f"   [Cảnh báo] Lỗi tại trang {page_num}: {e}")
                    break

            browser.close()

        return all_reviews


if __name__ == "__main__":
    # Danh sách sản phẩm mục tiêu (bạn có thể thêm bớt link sản phẩm TGDĐ tùy ý)
    TARGET_PRODUCTS = [
        {
            "product_id": "tgdd_a57",
            "product_name": "Samsung Galaxy A57 5G",
            "url": "https://www.thegioididong.com/dtdd/samsung-galaxy-a57-12gb-256gb/danh-gia",
            "max_pages": 5
        },
        {
            "product_id": "tgdd_ip15pm",
            "product_name": "iPhone 15 Pro Max",
            "url": "https://www.thegioididong.com/dtdd/iphone-15-pro-max/danh-gia",
            "max_pages": 15
        },
        {
            "product_id": "tgdd_s24u",
            "product_name": "Samsung Galaxy S24 Ultra",
            "url": "https://www.thegioididong.com/dtdd/samsung-galaxy-s24-ultra/danh-gia",
            "max_pages": 15
        }
    ]

    crawler = TGDDReviewCrawler(headless=True)
    dataset = []

    for prod in TARGET_PRODUCTS:
        reviews = crawler.crawl_product(
            product_id=prod["product_id"],
            product_name=prod["product_name"],
            base_url=prod["url"],
            max_pages=prod["max_pages"]
        )
        dataset.extend(reviews)

    if dataset:
        df = pd.DataFrame(dataset)
        df.drop_duplicates(subset=["review_id"], inplace=True)

        os.makedirs("data/raw", exist_ok=True)
        output_path = "data/raw/tgdd_reviews_raw.csv"
        df.to_csv(output_path, index=False, encoding="utf-8-sig")
        print(f"\nHOÀN TẤT! Đã lưu {len(df)} bình luận vào: {output_path}")
    else:
        print("\nKhông thu thập được dữ liệu nào.")