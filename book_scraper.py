import csv, random, time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin


BASE_URL = "https://books.toscrape.com/"
CSV_FILE = "books.csv"

def parse_books(session, url):     
    '''获取网页并解析 HTML。请求失败时返回 None。
    Web ページを取得して HTML を解析する。リクエストに失敗した場合は None を返す。
    '''
    try:
        response = session.get(url,timeout=15)  # 发送 GET 请求获取页面 / GET リクエストでページを取得する
        response.raise_for_status()  # 遇到 HTTP 4xx 或 5xx 时抛出异常 / HTTP 4xx・5xx の場合は例外を送出する
        response.encoding = response.apparent_encoding  # 按推测的字符编码解码响应 / 推定した文字コードでレスポンスをデコードする
    except requests.exceptions.HTTPError as error:
        print(f"HTTP 错误 / HTTP エラー：{error}")
        return None
    except requests.exceptions.Timeout:
        print("网页请求超时 / ページの取得がタイムアウトしました。")
        return None
    except requests.exceptions.RequestException as error:
        print(f"请求失败 / リクエストに失敗しました：{error}")
        return None
    soup = BeautifulSoup(response.text, "html.parser")  # 用 Beautiful Soup 解析 HTML / Beautiful Soup で HTML を解析する
    return soup


def fetch_page(session, current_url) -> tuple | None:
    '''返回当前页的书籍信息和下一页的 URL。请求失败时返回 None。
    現在のページの書籍情報と次のページの URL を返す。リクエストに失敗した場合は None を返す。
    '''
    page_books = {}
    soup = parse_books(session, current_url)
    if soup is None:
        return None
    book_number = 0
    for book in soup.select("ol.row > li"):
        title  = book.select_one("h3 a[title]")
        price  = book.select_one("p.price_color")
        rating = book.select_one("p.star-rating")
        stock  = book.select_one("p.availability")
        img_url = book.select_one("img[src]")
        href_url = book.select_one("h3 a[href]")
        if not all([title, price, rating, stock, img_url, href_url]) or len(rating.get("class", [])) < 2:
            print(
                "无法解析这本书的信息，已跳过。页面结构可能已更改。 / "
                "この書籍の情報を解析できなかったため、スキップしました。ページ構成が変わった可能性があります。"
                f" URL：{current_url}"
            )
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
    next_link = soup.select_one("li.next a")
    next_page_rel = next_link.get("href") if next_link else None
    next_page_abs = urljoin(current_url, next_page_rel) if next_page_rel else None
    return page_books , next_page_abs


def get_next_page(session, next_page_url):  # 获取下一页的书籍信息和后续链接 / 次のページの書籍情報とその先のリンクを取得する
    if not next_page_url:
        return None
    return fetch_page(session, next_page_url)


def scrape_books():  # 逐页采集并汇总书籍信息 / 各ページの書籍情報を収集してまとめる
    all_books = {}
    with requests.Session() as session:  # 各页共用同一个会话 / 全ページで同じセッションを使う
        session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3"
        })  # 设置浏览器的 User-Agent / ブラウザーの User-Agent を設定する
        result = fetch_page(session, BASE_URL)
        if result is None:
            return None
        page_books, next_page_url = result
        page_number = 1

        while True:
            if not page_books:
                print(
                    "未解析到任何书籍，已停止采集。 / "
                    "書籍情報を1件も取得できなかったため、収集を中止しました。"
                    f"（页码 / ページ番号：{page_number}）"
                )
                return None

            for book in page_books.values():
                all_books[len(all_books) + 1] = book

            if not next_page_url:
                break

            page_number += 1
            time.sleep(random.uniform(1, 2))
            result = get_next_page(session, next_page_url)
            if result is None:
                return None
            page_books, next_page_url = result

    return all_books


def save_csv(books):  # 将书籍信息写入 CSV 文件 / 書籍情報を CSV ファイルに保存する
    fieldnames = ["编号", "书籍标题", "价格", "评分", "库存", "图片URL", "书籍URL"]
    with open(CSV_FILE, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for number, book in books.items():
            writer.writerow({"编号": number, **book})


def main():  # 采集成功后保存结果 / 収集に成功したら結果を保存する
    books = scrape_books()
    if books is None:
        print("采集失败，未保存 CSV 文件。 / 収集に失敗したため、CSV ファイルは保存しませんでした。")
        return
    save_csv(books)
    print(
        f"采集完成 / 収集完了 | 书籍数量 / 書籍数：{len(books)} | 保存位置 / 保存先：{CSV_FILE}"
    )


if __name__ == "__main__":
    main()
