"""离线复算 SCBench 1.0 和 PakBench 1.0 的 AFiles 原始日志。"""

import argparse
from hashlib import sha256
from pathlib import Path
from statistics import median
from struct import unpack_from

ROOT = Path(__file__).resolve().parent
LOGS = (ROOT / "01-afiles-string/SCLOG.s", ROOT / "03-afiles-list/PAKLOG.s")
SC_HEADER = "name;status;bytes;na;a1;a2;a3;nb;b1;b2;b3"
PAK_HEADER = "name;status;bytes;n;t1;t2;t3;note"


def decode(blob):
    if (len(blob) < 10 or blob[:2] != b"\xff\xff" or blob[2] not in (2, 18)
            or blob[-2:] != b"\0\0" or len(blob) != 10 + 2 * unpack_from("<I", blob, 4)[0]):
        raise ValueError("不是完整的 AFiles String")
    return blob[8:-2].decode("utf-16le").splitlines()


def ms(fields):
    n, a, b, c = map(int, fields)
    if min(n, a, b, c) <= 0:
        raise ValueError("次数和批次总时间必须大于零")
    return median([a, b, c]) / n


def rate(count, t):
    return f"{count / (1000 * t):.3f}" if count else "—"


def scbench(lines):
    if not 1 < len(lines) <= 21:
        raise ValueError("SCBench 项目数异常")
    yield "## SCBench"
    yield ""
    yield "读取项的 A 是 AFilesB，B 是 AFiles。k 系列的 A 用加号，B 用块覆写。"
    yield "Shared64 的 A 额外保留旧引用。查询项的 A 和 B 分别为原引擎和优化引擎。"
    yield ""
    yield "| 项目 | A ms | B ms | A/B | A MB/s | B MB/s |"
    yield "| --- | ---: | ---: | ---: | ---: | ---: |"
    for line in lines[1:]:
        name, status, *values = line.split(";")
        if status == "FAIL":
            yield f"| {name} | FAIL | {' '.join(values)} | — | — | — |"
            continue
        if status != "OK" or len(values) != 9:
            raise ValueError(line)
        size = int(values[0])
        a, b = ms(values[1:5]), ms(values[5:])
        yield f"| {name} | {a:.3f} | {b:.3f} | {a/b:.2f}× | {rate(size,a)} | {rate(size,b)} |"


def pakbench(lines):
    if len(lines) < 3 or lines[1] != PAK_HEADER:
        raise ValueError("PakBench 表头异常")
    end, state, n, bad = lines[-1].split(";")
    records = lines[2:-1]
    if (end != "END" or state not in ("RUN", "STOP", "DONE") or
            int(n) != len(records) or int(n) > 36 or (state == "DONE" and int(n) != 36)):
        raise ValueError("PakBench 结尾记录异常")
    yield "## PakBench"
    yield ""
    yield f"记录状态 {state}，完成 {n}/36，差异或错误 {bad} 项。图片的每秒次数不含绘制。"
    yield ""
    yield "| 项目 | 结果 | ms | MB/s | 每秒解码次数 |"
    yield "| --- | --- | ---: | ---: | ---: |"
    errors = 0
    for line in records:
        name, status, size, n, a, b, c, note = line.split(";")
        if status in ("DIFF", "ERR"):
            if any(map(int, (n,a,b,c))):
                raise ValueError("校验失败项不应计时")
            errors += 1
            yield f"| {name} | {status} {note} | — | — | — |"
            continue
        if status != "OK":
            raise ValueError(line)
        t = ms([n,a,b,c])
        fps = f"{1000/t:.2f}" if name.startswith(("PNG ", "JPG ")) else "—"
        yield f"| {name} | OK | {t:.3f} | {rate(int(size),t)} | {fps} |"
    if errors != int(bad):
        raise ValueError("差异项数和日志尾部不一致")


def render(files):
    text = ["# 测速日志复算", "", "三轮批次毫秒取中位数后除以每轮次数。倍数按未舍入的单次时间计算，MB/s 使用十进制。"]
    for path in files:
        blob = path.read_bytes()
        lines = decode(blob)
        if lines and lines[0] == SC_HEADER:
            detail = scbench(lines)
        elif lines and lines[0] == "PakBench;1.0;36":
            detail = pakbench(lines)
        else:
            raise ValueError(f"未识别的日志格式 {path.name}")
        text.extend(["", *detail, "", f"原始文件 {path.name} · SHA-256 {sha256(blob).hexdigest()}"])
    return "\n".join(text) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("logs", type=Path, nargs="*", help="默认使用仓库中两份 G1 日志")
    ap.add_argument("-o", "--output", type=Path, help="指定 Markdown 报告文件")
    args = ap.parse_args()
    logs = args.logs or LOGS
    output = render(logs)
    if args.output:
        if args.output.resolve() in {p.resolve() for p in logs}:
            ap.error("请另选输出文件，保留原始日志")
        args.output.write_bytes(output.encode("utf8"))
    else:
        print(output, end="")
