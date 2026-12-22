import hashlib                                                          # 计算文件的 SHA-256 摘要，用于检查文件内容是否完整。
import re                                                               # 使用正则表达式检查文件名和摘要的格式。
import tkinter as tk                                                    # 把窗口工具包 tkinter 简写成 tk，后面用 tk.Tk() 创建主窗口。
import xml.etree.ElementTree as ET                                      # 用 ET 创建和读取 XML 格式的更新清单。
from pathlib import Path                                                # 用 Path 表示文件路径，可直接用 / 拼接目录和文件名。
from tempfile import TemporaryDirectory                                 # 用 with 创建临时目录，退出时自动清理。
from tkinter import filedialog, messagebox, simpledialog, ttk           # 导入选文件、提示、输入和界面控件。
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo          # 导入两种压缩方式及 ZIP 读写工具。

PROGRAM = Path(__file__).resolve()                                      # __file__ 指当前脚本，打包时要把它一并发给朋友。
PACKAGE = "update.mcmodupdate"                                          # 固定数据包文件名，启动时程序会在自己旁边查找它。
DEFAULT_PREFIX = ".minecraft/versions/1.20.1-Fabric/mods"               # 制作页默认填写的目标目录。
MANIFEST = "manifest.xml"                                               # 更新包里存放操作清单的文件名。
INVALID_CHARS = re.compile(r'[\x00-\x1f\\:*?"<>|]')                     # 匹配控制字符及不允许出现在路径段中的符号。
DEVICES = {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$", "CLOCK$"}   # Windows 保留的设备名。

