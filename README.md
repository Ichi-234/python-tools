# Python Tools

Python を独学しながら作成したツールをまとめています。売上データの確認や書籍情報の収集など、繰り返し発生する作業の自動化に取り組んでいます。

| ツール | 概要 | 開発状況 |
| --- | --- | --- |
| [CSV Validator](./csv_validator.py) | 売上 CSV の形式をチェックし、各明細の日付と地域をファイル名と照合します。 | 完成 |
| [Book Scraper](./book_scraper.py) | 練習用サイトから書籍情報を取得し、CSV に保存します。 | 改善中 |
| [Minecraft Update Helper](./minecraft_update_helper.py) | 更新パッケージの作成に向けて、パスやファイル名の規則を定義しています。 | 開発初期 |

## CSV Validator

売上 CSV をシステムに取り込む前に、別の日付や地域の明細が混ざっていないかを調べるコマンドラインツールです。最初のエラーを見つけた時点で処理を終了し、元のファイルは変更しません。

### 実行例

Python 3.9 以上の標準ライブラリだけで実行できます。以下の例は Python 3.11.9 で動作を確認しました。

`csv_validator.py` と同じディレクトリに、以下の内容を `sales_20261020_EAST.csv` という名前で保存します。文字コードは UTF-8 を指定してください。

```csv
order_id,order_date,region,salesperson,customer,product,quantity,unit_price,discount_rate
A001,2026-10-20,EAST,Sato,Customer01,Notebook,2,300,0
A002,2026-10-20,EAST,Tanaka,Customer02,Pen,1,120,0
```

リポジトリのルートで次のコマンドを実行します。別の場所にある CSV を調べる場合は、引数にそのファイルのパスを指定します。

```sh
python csv_validator.py sales_20261020_EAST.csv
```

チェックに合格すると、ヘッダーと明細の件数が中国語と日本語で表示されます。

```text
表头 / ヘッダー：order_id, order_date, region, salesperson, customer, product, quantity, unit_price, discount_rate
销售明细总数 / 売上明細の合計件数：2
```

次に、`A002` の `region` だけを `WEST` に変更して再実行します。3 行目の地域が、ファイル名の `EAST` と一致しないことを確認できます。

```text
检查失败 / チェック失敗 [sales_20261020_EAST.csv] | 物理行号 / 物理行番号：3 | region 与文件名不一致 / region がファイル名の地域と一致しません（文件名 / ファイル名：EAST | 明细 / 明細：'WEST'）
```

### チェック項目

| 対象 | 条件 |
| --- | --- |
| ファイル | 1 バイト以上、5 MiB 以下の通常ファイル。文字コードは UTF-8（BOM 付きにも対応） |
| ファイル名 | `sales_YYYYMMDD_REGION.csv` の形式。大文字・小文字を区別 |
| 日付・地域 | 日付は半角数字 8 桁で表した実在する日付。地域は `EAST`、`WEST`、`NORTH`、`SOUTH` のいずれか |
| ヘッダー | サンプルと同じ 9 項目を同じ順序で記載 |
| 明細 | 1 件以上。各明細は 9 列で、空欄・空白文字のみの値・NUL 文字を含む値は不可 |
| ファイル名との照合 | 各明細の `order_date`（`YYYY-MM-DD`）と `region` がファイル名の日付・地域と一致 |

数量（`quantity`）、単価（`unit_price`）、割引率（`discount_rate`）も空欄や NUL 文字のチェック対象です。数値の形式や範囲は検証しません。

### エラーの特定と終了コード

- 明細に問題がある場合は、ヘッダーを 1 行目として物理行番号を表示します。引用符で囲まれた値に改行が含まれる場合は、その明細の最終行を示します。
- 正常時は標準出力、エラー時は標準エラー出力を使います。ほかのプログラムから呼び出す場合は、終了コードで結果を判定できます。

| 終了コード | 意味 |
| --- | --- |
| `0` | チェック成功、または `--help` の表示 |
| `1` | ファイルの読み込みまたはチェックに失敗 |
| `2` | ファイルパスの指定漏れなど、引数のエラー |

## Book Scraper

[Books to Scrape](https://books.toscrape.com/) の一覧ページを順にたどり、書名、価格、評価、在庫状況、詳細ページの URL、画像の URL を取得します。

```sh
python -m pip install requests beautifulsoup4
python book_scraper.py
```

実行したディレクトリに `books.csv` を UTF-8（BOM 付き）で保存します。**同名のファイルがある場合は上書きします。**

## Minecraft Update Helper

Minecraft の更新パッケージを作成するためのツールです。現在は `pathlib` と `re` を使い、パスの取得やファイル名に使えない文字を検出する正規表現の定義まで実装しています。操作画面とパッケージ作成処理は未実装です。

操作画面には `tkinter`、パッケージの作成には `zipfile` と `tempfile`、更新内容の管理には `xml.etree.ElementTree`、ファイルの整合性確認には `hashlib` を使う予定です。

## 開発環境と実装の工夫

Windows 11 と Visual Studio Code を使用し、Git と GitHub でバージョン管理を行っています。ライブラリのドキュメントを参照しながら自分で処理の流れを考え、実装後はコードレビューと動作確認を通じて改善しました。

- **CSV Validator** では、`parse_filename()` でファイル名の日付を一度だけ解析し、`validate_row()` に日付と地域を引数で渡します。ファイル名の検証は、実際の CSV を用意せずに単独でテストできます。
- CSV の読み込みには `csv.reader` の厳格モードを使い、明細を 1 件ずつ処理します。`reader.line_num` を参照するため、改行を含む明細があっても元のファイル上の行番号を示せます。
- **Book Scraper** では、Requests で取得した HTML を Beautiful Soup で解析し、`urljoin()` で相対 URL を絶対 URL に変換します。通信にはタイムアウトを設定し、次のページの取得までに待ち時間を設けています。
