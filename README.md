# Python Tools

Pythonの独学を通じて開発している3つのツールです。売上データのチェック、書籍情報の収集、Minecraftの更新パッケージ作成に取り組んでいます。

## プロジェクト一覧

| プロジェクト | 主な機能 | 開発状況 |
|---|---|---|
| [CSV Validator](./csv_validator.py) | 売上CSVの列構成や空欄をチェックし、各行の日付・地域がファイル名と一致するかを検証します。 | 改善中 |
| [Book Scraper](./book_scraper.py) | 練習用サイト [Books to Scrape](https://books.toscrape.com/) の各ページから書名・価格・評価・在庫状況などを取得し、CSVに保存します。 | 改善中 |
| [Minecraft Update Helper](./minecraft_update_helper.py) | Minecraftの更新パッケージを作成するためのツールです。現在はファイル名やパスに関する定数と正規表現を定義しています。 | 開発初期 |

## 実行方法

Python 3 を使用し、リポジトリのルートで実行します。

### CSV Validator

`demo_data/inbox/` フォルダーを作成し、以下のサンプルデータを `sales_20261020_EAST.csv` という名前でその中に保存します。文字コードは UTF-8 を指定してください。

```csv
order_id,order_date,region,salesperson,customer,product,quantity,unit_price,discount_rate
A001,2026-10-20,EAST,Sample,Customer01,Notebook,2,300,0
```

`python csv_validator.py` を実行すると、ヘッダーと検証した明細の件数が表示されます。

### Book Scraper

```sh
python -m pip install requests beautifulsoup4
python book_scraper.py
```

書籍情報をカレントディレクトリの `books.csv` に保存します。同名のファイルがある場合は上書きします。

### Minecraft Update Helper

現在のスクリプトには、画面の表示や更新パッケージの作成処理はまだ含まれていません。

## 使用技術

- **言語**　Python
- **開発環境**　Windows 11、Visual Studio Code
- **バージョン管理**　Git、GitHub

### Python標準ライブラリ

| プロジェクト | モジュール | 用途 |
|---|---|---|
| CSV Validator | `csv`、`pathlib`、`datetime` | CSVの読み込み、ファイル名の解析、日付の照合 |
| Book Scraper | `urllib.parse`、`csv` | 相対URLの解決、取得したデータのCSV出力 |
| Book Scraper | `random`、`time` | ページ取得時のリクエスト間隔の調整 |
| Minecraft Update Helper | `pathlib`、`re` | スクリプトのパスの取得、ファイル名に使えない文字を検出する正規表現の定義 |

Minecraft Update Helperでは、今後 `tkinter` で操作画面を作成し、`zipfile` と `tempfile` で更新パッケージを作成する予定です。更新内容の管理には `xml.etree.ElementTree`、ファイルの整合性確認には `hashlib` を使う予定です。

### 外部ライブラリ

Book Scraperでは、以下の2つのライブラリを使用しています。

| ライブラリ | パッケージ名 | 用途 |
|---|---|---|
| Requests | `requests` | HTTPリクエストの送信、タイムアウトの設定 |
| Beautiful Soup 4 | `beautifulsoup4` | HTMLの解析、CSSセレクタによる書籍情報と次ページへのリンクの抽出 |

## 開発で意識していること

- 可読性を考慮したコードの記述
- 関数ごとの責務の明確化
- 不正な入力や例外への対応
- データの整合性の確保
- 保守性と再利用性の向上

## 学習・開発方針

ライブラリのドキュメントなどを参照しながら、
自分で処理の流れを考え、実装しています。

実装後はコードレビューや動作確認を通じて、
問題点の発見と改善に取り組んでいます。
