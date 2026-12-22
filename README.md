# Python Tools

Pythonの独学を通じて開発している3つのツールです。売上データのチェック、書籍情報の収集、Minecraftの更新パッケージ作成に取り組んでいます。

## プロジェクト一覧

| プロジェクト | 主な機能 | 開発状況 |
|---|---|---|
| CSV Validator | 売上CSVの列構成や空欄をチェックし、各行の日付・地域がファイル名と一致するかを検証します。 | 改善中 |
| Book Scraper | 練習用サイト [Books to Scrape](https://books.toscrape.com/) の各ページから書名・価格・評価・在庫状況などを取得し、CSVに保存します。 | 改善中 |
| Minecraft Update Helper | Minecraftの更新に必要なファイルを管理し、配布用のZIPファイルの作成を支援します。 | 開発中 |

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
| Minecraft Update Helper | `tkinter`、`tkinter.ttk` | GUIの構築、ファイル選択ダイアログの表示 |
| Minecraft Update Helper | `pathlib`、`tempfile`、`zipfile` | ファイルパスの操作、一時ディレクトリの管理、ZIPファイルの作成 |
| Minecraft Update Helper | `hashlib`、`re`、`xml.etree.ElementTree` | ハッシュ値の計算、正規表現による文字列処理、XMLの解析 |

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
