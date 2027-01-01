"""在电脑上生成计算器可直接读取的 String、List 和图片资源。"""

import argparse
from io import BytesIO
from pathlib import Path
from struct import pack

PREFIX = "PNG\0".encode("utf-16le")
PNG = b"\x89PNG\r\n\x1a\n"


def string(data, kind=0x02):
    """包装原始字节。奇数长度需要调用者另存原始字节数。"""
    if kind not in (0x02, 0x12):
        raise ValueError("String 头只能是 02 或 12")
    padded = data + bytes(len(data) % 2)
    return pack("<HHI", 0xFFFF, kind, len(padded) // 2) + padded + bytes(2)


def objects(records, kind=0x06):
    """records 已分别序列化，文件中按相反顺序排放。"""
    marker = {0x06: 0xFFFF, 0x16: 0xFFFE}[kind]
    return pack("<HHI", marker, kind, len(records)) + b"".join(reversed(records))


def image(data, kind=0x02):
    if not data.startswith((PNG, b"\xff\xd8\xff")):
        raise ValueError("请传入 PNG 或 JPEG 文件")
    return string(PREFIX + data, kind)


def words(data):
    """把 1 到 4096 个小端 16 位数存入单行 RGB PNG。"""
    from PIL import Image

    if not 2 <= len(data) <= 8192 or len(data) % 2:
        raise ValueError("单页应为 2 到 8192 个字节，长度须为偶数")
    width = len(data) // 2
    rgb = bytearray(3 * width)
    rgb[1::3] = data[1::2]
    rgb[2::3] = data[0::2]
    stream = BytesIO()
    Image.frombytes("RGB", (width, 1), bytes(rgb)).save(stream, "PNG", compress_level=9)
    return stream.getvalue()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=["string", "list", "image", "images", "words"])
    ap.add_argument("inputs", nargs="+", type=Path, help="原始输入文件，List 按命令行次序编号")
    ap.add_argument("-o", "--output", required=True, type=Path)
    ap.add_argument("--string-head", choices=["02", "12"], default="02")
    ap.add_argument("--list-head", choices=["06", "16"])
    args = ap.parse_args()
    is_list = args.mode in ("list", "images")
    if not is_list and (len(args.inputs) != 1 or args.list_head):
        ap.error("单对象模式只接收一个文件，不使用 --list-head")
    if args.output.resolve() in {p.resolve() for p in args.inputs}:
        ap.error("输入、输出不能是同一文件")
    try:
        records = []
        for path in args.inputs:
            data = path.read_bytes()
            if args.mode == "words":
                data = words(data)
            encode = image if args.mode in ("image", "images", "words") else string
            records.append(encode(data, int(args.string_head, 16)))
        if is_list:
            result = objects(records, int(args.list_head or "06", 16))
        else:
            result = records[0]
        args.output.write_bytes(result)
    except (ValueError, OSError, ImportError) as exc:
        ap.error(str(exc))
    print(f"{args.output}  {len(result)} B")


if __name__ == "__main__":
    main()
