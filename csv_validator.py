import argparse
import csv
import re
import stat
import sys
from datetime import datetime
from pathlib import Path

MAX_FILE_SIZE = 5 * 1024 * 1024             # 5 MiB

REGIONS = frozenset({"EAST", "WEST", "NORTH", "SOUTH"})
EXPECTED_HEADER = [
    "order_id", "order_date", "region",
    "salesperson", "customer", "product",
    "quantity", "unit_price", "discount_rate",
]


def main() -> int:
    # argparse：命令行参数解析，ArgumentParser：这个模块里的解析器类，description：显示帮助信息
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

    print(f"检查失败 [{sales}] {message}", file=sys.stderr)  # stderr 输出错误信息，stdout 输出正常信息
    return 1
     

def parse_filename(sales: Path) -> tuple[str, str]:
    """只解析文件名，返回 YYYY-MM-DD 格式的日期和地区。"""
    if sales.suffix != ".csv":
        raise ValueError(f"文件扩展名应为 .csv，实际为 {sales.suffix!r}")   # !r 使用 repr() 显示原值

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


def csv_checker(sales: Path) -> int:
    """遇到第一个错误就停止，全部通过时返回明细条数。"""
    validate_file(sales)
    file_date, region = parse_filename(sales)
    count = 0
    with sales.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, strict=True)  # 严格解析 CSV
        try:
            validate_header(next(reader, []))
            for row in reader:
                validate_row(row, reader.line_num, file_date, region)
                count += 1
        except UnicodeDecodeError:
            raise ValueError("文件编码错误，请使用 UTF-8，可带 BOM") from None
        except csv.Error as exc:
            raise ValueError(f"物理行号 {reader.line_num}，CSV 解析失败，{exc}") from exc   # 向上传播到 main()，由 main() 捕获并打印错误信息，表达意图更准确

    if count == 0:
        raise ValueError("文件只有表头，没有销售明细")
    return count


def validate_row(row: list[str], line_num: int, file_date: str, region: str) -> None:   # 限定输入类型
    """检查一条明细。跨行记录使用最后一个物理行号。"""
    location = f"物理行号 {line_num}"
    if len(row) != len(EXPECTED_HEADER):
        raise ValueError(f"{location}，应有 {len(EXPECTED_HEADER)} 列，实际为 {len(row)} 列")

    for field, cell in zip(EXPECTED_HEADER, row):
        if not cell.strip():
            raise ValueError(f"{location}，字段 {field} 为空")
        if "\x00" in cell:
            raise ValueError(f"{location}，字段 {field} 含 NUL 字符")

    if row[1] != file_date:
        raise ValueError(f"{location}，order_date 应为 {file_date}，实际为 {row[1]!r}")
    if row[2] != region:
        raise ValueError(f"{location}，region 应为 {region}，实际为 {row[2]!r}")
    

def validate_file(sales: Path) -> None:
    """确认路径指向普通文件，且文件大小在允许范围内。"""
    info = sales.stat()
    if not stat.S_ISREG(info.st_mode):      # stat.S_ISREG() 检查是否为普通文件
        raise ValueError("需要普通文件，请检查是否传入了目录")
    if info.st_size == 0:                   # 文件是否为空
        raise ValueError("文件为空")
    if info.st_size > MAX_FILE_SIZE:        # 文件大小是否超过限制
        raise ValueError(f"文件大小超过 {MAX_FILE_SIZE / 1024**2:g} MiB，实际为 {info.st_size} 字节")


def validate_header(header: list[str]) -> None:
    """表头必须包含全部字段，且顺序一致。"""
    if not header:
        raise ValueError("文件缺少表头或首行为空")
    if len(header) != len(EXPECTED_HEADER):
        raise ValueError(f"表头应有 {len(EXPECTED_HEADER)} 列，实际为 {len(header)} 列")
    if header != EXPECTED_HEADER:
        raise ValueError(f"表头字段或顺序不匹配，应为 {','.join(EXPECTED_HEADER)}")



if __name__ == "__main__":
    sys.exit(main())     # main() 返回 0 表示正常退出，返回 1 表示异常退出
