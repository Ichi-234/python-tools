import csv 
from pathlib import Path
from datetime import datetime
import argparse   # 未做GUI时用CMD运行时使用
import logging
import re

REGION = ["EAST", "WEST", "NORTH", "SOUTH"]       # 支持的地区列表

def main(): 
    # 创建解译器
    parser = argparse.ArgumentParser(description="CSV 验证器")              
    # 添加接收的参数
    parser.add_argument("sales", type=Path, help="用于验证检查CSV文件")
    # 解析用户输入
    args = parser.parse_args()  # 传入的文件名格式：sales_20261020_EAST.csv
    # 使用结果并赋值
    sales = args.sales
    csv_checker(sales)
    

def time_check(date_str:str) -> bool:     # 时间格式校验器，返回布尔值。  
    "验证日期格式是否正确，正确返回True，错误返回False"
    if not isinstance(date_str,str):             # 是否是字符串
        return False
    if not re.fullmatch(r"[0-9]{8}", date_str):  # 是否是八位数字
        return False
    try:
        datetime.strptime(date_str, "%Y%m%d")    # 是否是有效日期
        return True
    except ValueError:
        return False

def region_check(file_region:str) -> bool:   # 地区校验器
    """验证地区是否匹配，返回布尔值"""
    if file_region in REGION:
        return True
    else:
        return False
    

def csv_checker(sales:Path):                # 检查CSV数据，日期匹配问题
    """检查CSV数据，日期匹配问题"""
    file_name = sales.stem.split("_")
    file_date = file_name[1]
    file_region = file_name[2]
    if file_name[0] != "sales":
        raise ValueError(f"文件名类型出错，文件名应为:sales_YYYYMMDD_地区.csv，实际为：{sales.stem}")
    if not time_check(file_date):
        raise ValueError(f"文件名日期格式不正确，实际为：{file_date}，应为：八位数的YYYYMMDD")
    if not region_check(file_region):
        raise ValueError(f"文件名地区格式不正确，支持的地区有{REGION[0:4]}，实际为：{file_region}")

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
        
        
        filedate_check = datetime.strptime(file_date,"%Y%m%d").strftime("%Y-%m-%d")
        for row in reader:
            if row is None or len(row) != len(expected):                                            # 校验行完整性
                raise ValueError(f"当前行数据不完整或缺失，行：{row}，物理行号:{reader.line_num}")
            if any(not cell.strip() or "\x00" in cell for cell in row):                             # 校验行是否为空或被污染 
                raise ValueError(f"该行为空或数据被污染，行：{row}，物理行号:{reader.line_num}")
            if filedate_check != row[1]:                                                            # 校验行日期一致性
                raise ValueError(f"文件名日期和表格内日期不一致，当前行:{row}，物理行号:{reader.line_num}，文件日期：{file_date}，表格日期：{row[1]}")
            if file_region != row[2]:                                                               # 校验行地区一致性
                raise ValueError(f"表格内销售区域与文件名销售区域不一致，表格区域：{row[2]}，物理行号:{reader.line_num}，文件区域{file_region}")
            count += 1 
        if count == 0:
            raise ValueError(f"该文件只有表头，没有销售明细。")                                      # 校验行数
        print(f"以上总共{count}行销售数据。")


if __name__ == "__main__":
    main()

