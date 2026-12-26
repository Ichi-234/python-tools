import argparse
import csv
import re
import stat
import sys
from datetime import datetime
from pathlib import Path

MAX_FILE_SIZE = 5 * 1024 * 1024             # 文件大小上限为 5 MiB / ファイルサイズの上限は 5 MiB

REGIONS = frozenset({"EAST", "WEST", "NORTH", "SOUTH"})
EXPECTED_HEADER = [
    "order_id", "order_date", "region",
    "salesperson", "customer", "product",
    "quantity", "unit_price", "discount_rate",
]


def main() -> int:
    # argparse.ArgumentParser 解析命令行参数，description 指定帮助说明。 / argparse.ArgumentParser でコマンドライン引数を解析し、description でヘルプの説明文を指定する。
    parser = argparse.ArgumentParser(description="检查销售 CSV 文件 / 売上 CSV ファイルをチェックします。")
    parser.add_argument("sales", type=Path, help="待检查的文件路径（sales_YYYYMMDD_地区.csv） / チェック対象のファイルパス（sales_YYYYMMDD_地域.csv）")
    sales = parser.parse_args().sales
    try:
        count = csv_checker(sales)
    except FileNotFoundError:
        message = "文件不存在 / ファイルが見つかりません"
    except PermissionError:
        message = "没有文件读取权限 / ファイルの読み取り権限がありません"
    except (OSError, ValueError) as exc:
        message = str(exc)
    else:
        print(f"表头 / ヘッダー：{', '.join(EXPECTED_HEADER)}")
        print(f"销售明细总数 / 売上明細の合計件数：{count}")
        return 0

    print(f"检查失败 / チェック失敗 [{sales}] | {message}", file=sys.stderr)  # 错误信息输出到 stderr，正常结果输出到 stdout。 / エラーは stderr に、正常な結果は stdout に出力する。
    return 1
     

def parse_filename(sales: Path) -> tuple[str, str]:
    """只解析文件名，返回 YYYY-MM-DD 格式的日期和地区。 / ファイル名だけを解析し、日付（YYYY-MM-DD 形式）と地域を返す。"""
    if sales.suffix != ".csv":
        raise ValueError(f"扩展名应为 .csv / 拡張子は .csv にしてください（实际值 / 実際の値：{sales.suffix!r}）")   # !r 用 repr() 显示原值。 / !r で値を repr() 形式で表示する。

    parts = sales.stem.split("_")
    if len(parts) != 3:
        raise ValueError(f"文件名应为 sales_YYYYMMDD_地区.csv / ファイル名は sales_YYYYMMDD_地域.csv の形式にしてください（实际值 / 実際の値：{sales.name!r}）")

    kind, date_str, region = parts
    if kind != "sales":
        raise ValueError(f"文件名前缀应为 sales / ファイル名の接頭辞は sales にしてください（实际值 / 実際の値：{kind!r}）")
    if not re.fullmatch(r"[0-9]{8}", date_str):
        raise ValueError(f"文件名日期应为 8 位半角数字 / ファイル名の日付は半角数字 8 桁で指定してください（YYYYMMDD） | 实际值 / 実際の値：{date_str!r}")

    try:
        file_date = datetime.strptime(date_str, "%Y%m%d").date()
    except ValueError:
        raise ValueError(f"文件名中的日期不存在 / ファイル名に存在しない日付が指定されています：{date_str!r}") from None    
    if region not in REGIONS:
        allowed = ", ".join(sorted(REGIONS))
        raise ValueError(f"文件名中的地区无效 / ファイル名の地域が無効です（允许的地区 / 指定可能な地域：{allowed} | 实际值 / 実際の値：{region!r}）")

    return file_date.isoformat(), region


def csv_checker(sales: Path) -> int:
    """遇到第一个错误就停止，全部通过时返回明细条数。 / 最初のエラーで処理を中止し、すべてのチェックに合格した場合は明細の件数を返す。"""
    validate_file(sales)
    file_date, region = parse_filename(sales)
    count = 0
    with sales.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, strict=True)  # 以严格模式解析 CSV。 / CSV を厳格モードで解析する。
        try:
            validate_header(next(reader, []))
            for row in reader:
                validate_row(row, reader.line_num, file_date, region)
                count += 1
        except UnicodeDecodeError:
            raise ValueError("文件编码错误，请使用 UTF-8（可带 BOM） / 文字コードが不正です。UTF-8（BOM 付き・なしのどちらも可）を使用してください。") from None
        except csv.Error as exc:
            raise ValueError(f"物理行号 / 物理行番号：{reader.line_num} | CSV 解析失败 / CSV の解析に失敗しました：{exc}") from exc   # 保留原始异常，由 main() 捕获并显示错误。 / 元の例外を原因として残し、main() で例外を捕捉してエラーを表示する。

    if count == 0:
        raise ValueError("文件只有表头，没有销售明细 / ヘッダーのみで、売上明細がありません")
    return count


def validate_row(row: list[str], line_num: int, file_date: str, region: str) -> None:   # 标注参数类型 / 引数の型を明示する
    """检查一条明细。跨行记录使用最后一个物理行号。 / 明細を 1 件チェックする。複数行にまたがる場合は、最後の物理行の番号を使う。"""
    location = f"物理行号 / 物理行番号：{line_num}"
    if len(row) != len(EXPECTED_HEADER):
        raise ValueError(f"{location} | 明细列数不符 / 明細の列数が一致しません（规定列数 / 必要な列数：{len(EXPECTED_HEADER)} | 实际列数 / 実際の列数：{len(row)}）")

    for field, cell in zip(EXPECTED_HEADER, row):
        if not cell.strip():
            raise ValueError(f"{location} | 空字段 / 値が空の項目：{field}")
        if "\x00" in cell:
            raise ValueError(f"{location} | 含 NUL 字符的字段 / NUL 文字を含む項目：{field}")

    if row[1] != file_date:
        raise ValueError(f"{location} | order_date 与文件名不一致 / order_date がファイル名の日付と一致しません（文件名 / ファイル名：{file_date} | 明细 / 明細：{row[1]!r}）")
    if row[2] != region:
        raise ValueError(f"{location} | region 与文件名不一致 / region がファイル名の地域と一致しません（文件名 / ファイル名：{region} | 明细 / 明細：{row[2]!r}）")
    

def validate_file(sales: Path) -> None:
    """确认路径指向普通文件，且文件大小在允许范围内。 / 指定されたパスが通常ファイルを指し、サイズが許容範囲内であることを確認する。"""
    info = sales.stat()
    if not stat.S_ISREG(info.st_mode):      # 用 stat.S_ISREG() 判断是否为普通文件。 / stat.S_ISREG() で通常ファイルかどうかを判定する。
        raise ValueError("请指定普通文件，并确认没有传入目录 / 通常ファイルを指定してください。ディレクトリを指定していないか確認してください。")
    if info.st_size == 0:                   # 检查文件是否为空 / 空ファイルかどうかを確認する
        raise ValueError("文件为空 / ファイルが空です")
    if info.st_size > MAX_FILE_SIZE:        # 检查文件大小是否超过上限 / ファイルサイズが上限を超えていないか確認する
        raise ValueError(f"文件大小超过上限 / ファイルサイズが上限を超えています（上限：{MAX_FILE_SIZE / 1024**2:g} MiB | 实际大小（字节） / 実際のサイズ（バイト）：{info.st_size}）")


def validate_header(header: list[str]) -> None:
    """表头必须包含全部字段，且顺序一致。 / ヘッダーにはすべての項目が指定の順序で並んでいる必要がある。"""
    if not header:
        raise ValueError("文件缺少表头或首行为空 / ヘッダーがないか、先頭行が空です")
    if len(header) != len(EXPECTED_HEADER):
        raise ValueError(f"表头列数不符 / ヘッダーの列数が一致しません（规定列数 / 必要な列数：{len(EXPECTED_HEADER)} | 实际列数 / 実際の列数：{len(header)}）")
    if header != EXPECTED_HEADER:
        raise ValueError(f"表头字段或顺序不匹配 / ヘッダーの項目名または順序が一致しません | 正确的表头 / 正しいヘッダー：{','.join(EXPECTED_HEADER)}")



if __name__ == "__main__":
    sys.exit(main())     # main() 返回 0 表示成功，返回 1 表示检查失败。 / main() の戻り値は成功時に 0、チェック失敗時に 1 となる。
