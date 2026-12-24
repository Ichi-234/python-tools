import argparse
import csv
import re
import stat
import sys
from datetime import datetime
from pathlib import Path

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MiB
REGIONS = frozenset({"EAST", "WEST", "NORTH", "SOUTH"})
EXPECTED_HEADER = [
    "order_id", "order_date", "region",
    "salesperson", "customer", "product",
    "quantity", "unit_price", "discount_rate",
]


def main() -> int:
    parser = argparse.ArgumentParser(description="检查销售 CSV 文件")
    parser.add_argument("sales", type=Path, help="待检查的 sales_YYYYMMDD_地区.csv 路径")
    sales = parser.parse_args().sales
    try:
        count = csv_checker(sales)
    except FileNotFoundError:
        message = "文件不存在"
    except PermissionError:
        message = "没有读取权限"
    except (OSError, ValueError) as exc:
        message = str(exc)
    else:
        print(f"表头：{', '.join(EXPECTED_HEADER)}")
        print(f"以上总共{count}行销售数据。")
        return 0

    print(f"检查失败 [{sales}] {message}", file=sys.stderr)
    return 1
    

def parse_filename(sales: Path) -> tuple[str, str]:
    """只解析文件名，返回 YYYY-MM-DD 格式的日期和地区。"""
    if sales.suffix != ".csv":
        raise ValueError(f"文件扩展名应为 .csv，实际为 {sales.suffix!r}")

    parts = sales.stem.split("_")
    if len(parts) != 3:
        raise ValueError(f"文件名应为 sales_YYYYMMDD_地区.csv，实际为 {sales.name!r}")

    kind, date_str, region = parts
    if kind != "sales":
        raise ValueError(f"文件名前缀应为 sales，实际为 {kind!r}")
    if not re.fullmatch(r"[0-9]{8}", date_str):
        raise ValueError(f"文件名日期应为 8 位半角数字 YYYYMMDD，实际为 {date_str!r}")

    try:
        file_date = datetime.strptime(date_str, "%Y%m%d").date()
    except ValueError:
        raise ValueError(f"文件名日期不存在，实际为 {date_str!r}") from None

    if region not in REGIONS:
        allowed = ", ".join(sorted(REGIONS))
        raise ValueError(f"文件名地区应为 {allowed} 之一，实际为 {region!r}")

    return file_date.isoformat(), region




def csv_checker(sales:Path):                # 检查CSV数据，日期匹配问题
    """检查CSV数据，日期匹配问题"""
    valid_date, region = parse_filename(sales)
    count = 0
    size = sales.stat().st_size  # 获取文件大小
    if size > 5 * 1024 * 1024:   # 检查文件大小
        raise ValueError(f"文件大小超过5MiB，当前文件大小：{size/1024/1024}Mib。")
    if size == 0:
        raise ValueError(f"错误，文件为空文件。")

    with sales.open("r",encoding="utf-8-sig",newline="") as file:

        expected = [
            "order_id", "order_date", "region",
            "salesperson", "customer", "product",
            "quantity", "unit_price", "discount_rate"
            ]
        reader = csv.reader(file,strict=True)
        header = next(reader,None)

        if header is None or len(header) != len(expected):                                          # 校验表头列数
            raise ValueError(f"表头的数据超出或缺失，亦或为空，当前表头：{header}")

        if header != expected:                                                                      # 校验表头数据匹配
            raise ValueError(f"表头的顺序或字段不匹配，当前表头：{header}")
        print(f"表头：{header}。")


        if valid_date is not None:
            filedate_check = valid_date.strftime("%Y-%m-%d")
        for row in reader:
            if row is None or len(row) != len(expected):                                            # 校验行完整性
                raise ValueError(f"当前行数据不完整或缺失，行：{row}，物理行号:{reader.line_num}")
            if any(not cell.strip() or "\x00" in cell for cell in row):                             # 校验行是否为空或被污染 
                raise ValueError(f"该行为空或数据被污染，行：{row}，物理行号:{reader.line_num}")
            if filedate_check != row[1]:                                                            # 校验行日期一致性
                raise ValueError(f"文件名日期和表格内日期不一致，当前行:{row}，物理行号:{reader.line_num}，文件日期：{filedate_check}，表格日期：{row[1]}")
            if region != row[2]:                                                                    # 校验行地区一致性
                raise ValueError(f"表格内销售区域与文件名销售区域不一致，表格区域：{row[2]}，物理行号:{reader.line_num}，文件区域：{region}")
            count += 1
        if count == 0:
            raise ValueError(f"该文件只有表头，没有销售明细。")                                      # 校验行数
        print(f"以上总共{count}行销售数据。")


if __name__ == "__main__":
    main()

