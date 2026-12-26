from ast import main
import csv, random, time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE = "https://books.toscrape.com/"
url = BASE
books_data = []
rating_map = {"One": "1星", "Two": "2星", "Three": "3星", "Four": "4星", "Five": "5星"}

session = requests.Session()
session.headers["User-Agent"] = "Mozilla/5.0 (compatible; book-scraper/1.0)"

page_no = 1
while url:
    resp = session.get(url, timeout=15)
    resp.raise_for_status()          # 非 2xx 直接抛异常
    resp.encoding = "utf-8"          # 关键：响应头没写 charset
    soup = BeautifulSoup(resp.text, "html.parser")

    for book in soup.select("li.col-xs-6 article.product_pod"):
        title_tag  = book.select_one("h3 a[title]")
        price_tag  = book.select_one("p.price_color")
        rating_tag = book.select_one("p.star-rating")
        stock_tag  = book.select_one("p.instock.availability")
        img_tag    = book.select_one("img[src]")
        href_tag   = book.select_one("a[href]")
        if not all([title_tag, price_tag, rating_tag, stock_tag, img_tag, href_tag]):
            continue                 # 结构异常就跳过，别炸掉整轮

        rating = rating_tag["class"][1]
        books_data.append({
            "书名": title_tag["title"],
            "价格": price_tag.text.strip(),
            "评级": rating_map.get(rating, "未知"),
            "库存状态": "有货" if "In stock" in stock_tag.text else "无货",
            "详情页链接": urljoin(url, href_tag["href"]),
            "图片链接": urljoin(url, img_tag["src"]),
        })

    next_tag = soup.select_one("ul.pager li.next a")
    url = urljoin(url, next_tag["href"]) if next_tag else None
    print(f"第 {page_no} 页完成，累计 {len(books_data)} 条")
    page_no += 1
    if url:
        time.sleep(random.uniform(0.1, 0.3))

with open("books.csv", "w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(books_data[0].keys()))
    writer.writeheader()
    writer.writerows(books_data)
print(f"共 {len(books_data)} 条，已写入 books.csv")


def fetch_page():       # 调用 fetch_page 函数，开始抓取网页数据
    1

def parse_books():      # 调用 parse_books 函数，解析网页数据
    1

def get_next_page():    # 调用 get_next_page 函数，获取下一页链接
    1

def scrape_books():     # 调用 scrape_books 函数，抓取所有书籍数据
    1

def save_csv():         # 调用 save_csv 函数，将抓取的数据保存为 CSV 文件
    1

def main():             # 调用 main 函数，开始执行程序
    1


if __name__ == "__main__":
    main()