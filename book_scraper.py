import re
import csv, random, time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin


######################################################################################################

URL = "https://books.toscrape.com/"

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
    except requests.exceptions.Timeout:
        print("网页请求超时")
    except requests.exceptions.RequestException as error:
        print(f"请求异常: {error}")
    soup = BeautifulSoup(response.text, "html.parser")  # 使用 BeautifulSoup 解析网页内容
    return soup



def fetch_page():       # 调用 fetch_page 函数，开始抓取网页数据
    page_books = {}
    soup = parse_books(URL)
    book_number = 0
    for book in soup.select("ol.row > li"):
        title  = book.select_one("h3 a[title]")
        price  = book.select_one("p.price_color")
        rating = book.select_one("p.star-rating")
        stock  = book.select_one("p.availability").get_text(strip=True)
        img_url = book.select_one("img")
        href_url = book.select_one("h3 a[href]")
        book_number += 1
        if not all([title, price, rating, stock, img_url, href_url]):
            print("第{page}页网页结构可能发生变化，无法解析书籍信息")
            continue

        page_books.update({
            book_number: {
                "title": title["title"],
                "price": price.get_text(strip=True),
                "rating": rating["class"][1],
                "stock": stock,
                "img_url": urljoin(URL, img_url["src"]),
                "href_url": urljoin(URL, href_url["href"])
            }
        })
    book_number = 0
    return page_books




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