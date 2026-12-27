import csv, random, time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin


BASE_URL = "https://books.toscrape.com/"
NEXT_PAGE_URL = ""
ALL_BOOKS = {}
CSV_FILE = "books.csv"

def parse_books(url):     
    '''调用 parse_books 函数，解析网页数据'''
    s = requests.session()  # 创建一个会话对象，用于保持连接和管理 cookies
    s.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3"
    })   # 设置请求头，模拟浏览器访问
    try:
        response = s.get(url,timeout=15)                # 发送 GET 请求，获取网页内容
        response.raise_for_status()                     # 如果响应状态码不是 200，会抛出异常
        response.encoding = response.apparent_encoding  # 设置响应编码为网页实际编码
    except requests.exceptions.HTTPError as error:
        print(f"HTTP 错误: {error}")
        return None
    except requests.exceptions.Timeout:
        print("网页请求超时")
        return None
    except requests.exceptions.RequestException as error:
        print(f"请求异常: {error}")
        return None
    soup = BeautifulSoup(response.text, "html.parser")  # 使用 BeautifulSoup 解析网页内容
    return soup



def fetch_page(current_url) -> tuple:
    '''调用 fetch_page 函数，抓取当前页面的书籍信息，并返回书籍信息和下一页链接'''
    page_books = {}
    soup = parse_books(current_url)
    if soup is None:
        return {}, None
    book_number = 0
    for book in soup.select("ol.row > li"):
        title  = book.select_one("h3 a[title]")
        price  = book.select_one("p.price_color")
        rating = book.select_one("p.star-rating")
        stock  = book.select_one("p.availability")
        img_url = book.select_one("img[src]")
        href_url = book.select_one("h3 a[href]")
        if not all([title, price, rating, stock, img_url, href_url]) or len(rating.get("class", [])) < 2:
            print(f"页面 {current_url} 的网页结构可能发生变化，无法解析书籍信息")
            continue
        stock = stock.get_text(strip=True)
        img_url = img_url.get("src")
        href_url = href_url.get("href")
        book_number += 1

        page_books.update({
            book_number: {
                "书籍标题": title["title"],
                "价格": price.get_text(strip=True),
                "评分": rating["class"][1],
                "库存": stock,
                "图片URL": urljoin(current_url, img_url),
                "书籍URL": urljoin(current_url, href_url)
            }
        })
    book_number = 0
    next_link = soup.select_one("li.next a")
    next_page_rel = next_link.get("href") if next_link else None
    next_page_abs = urljoin(current_url, next_page_rel) if next_page_rel else None
    return page_books , next_page_abs




def get_next_page():    # 调用 get_next_page 函数，获取下一页链接
    global NEXT_PAGE_URL
    if not NEXT_PAGE_URL:
        return {}, None
    page_books, NEXT_PAGE_URL = fetch_page(NEXT_PAGE_URL)
    return page_books, NEXT_PAGE_URL

def scrape_books():     # 调用 scrape_books 函数，抓取所有书籍数据
    global NEXT_PAGE_URL, ALL_BOOKS
    ALL_BOOKS = {}
    page_books, next_page_rel_url = fetch_page(BASE_URL)
    NEXT_PAGE_URL = next_page_rel_url

    while page_books:
        for book in page_books.values():
            ALL_BOOKS[len(ALL_BOOKS) + 1] = book

        if not NEXT_PAGE_URL:
            break
        time.sleep(random.uniform(1, 2))
        page_books, NEXT_PAGE_URL = get_next_page()

    return ALL_BOOKS

def save_csv():         # 调用 save_csv 函数，将抓取的数据保存为 CSV 文件
    fieldnames = ["编号", "书籍标题", "价格", "评分", "库存", "图片URL", "书籍URL"]
    with open(CSV_FILE, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for number, book in ALL_BOOKS.items():
            writer.writerow({"编号": number, **book})

def main():             # 调用 main 函数，开始执行程序
    scrape_books()
    save_csv()
    print(f"抓取完成：共保存 {len(ALL_BOOKS)} 本书到 {CSV_FILE}")


if __name__ == "__main__":
    main()
