# PakBench · 36 项资源读写测试

**[下载 PakBench.hpappdir.zip](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip)**

解压后，用 HP Connectivity Kit 将整个 `PakBench.hpappdir` 文件夹传入计算器。按 Enter 开始测试。在结果页使用左右键翻页，按 Enter 切换单位，按 Esc 退出。若首次启动时显示空白页，在应用内按 Shift + 1 进入 Main，选择“检查”，退出后重新打开应用。

## 真机结果与日志索引

[PAKLOG.s](../PAKLOG.s) 来自 HP Prime G1 真机，固件为 `20260909-backdoorfix`。36 项测试中有 35 项通过校验。`PlusNUL` 使用 `+` 拼接两段以零开头的 String，预期长度为 4096 个单元，实际为 0。程序记录 `DIFF len 0/4096` 后跳过该项计时，继续测试另外两种拼接方式。

| 测试内容 | 对应日志项 | 详细分析 |
| --- | --- | --- |
| 整页读取与局部读取 | `BytesLoop` 和 `FileSlice` 包含文件读取，`Slice` 使用已缓存的页面 | [文件读取与页内偏移](../../01-afiles-string/#页内偏移) |
| 含零数据的拼接 | `PlusNUL`、`WriteNUL`、`BitJoin` | [二进制字符串拼接](../../02-string-overwrite/) |
| 文件头兼容性 | `S02`、`S12` 和 `L06`、`L16` 对应的四种组合 | [List 文件布局](../) |
| 图片解码 | `file`、`mem`、`list` 均计时至 GROB 解码完成，仅 `file` 包含文件读取 | [PNG 和 JPEG 对照](../../04-image-decode/) |
| PNG 数据还原 | `memG` 测量解码时间，`take` 测量取数时间，`fileS` 覆盖从文件到 String 的完整流程 | [PNG 存储二进制数据](../../05-png-data/) |

## 计时方法与日志复算

各项测试先校验结果，预热后确定每轮循环次数，再计时三轮。每行日志依次记录项目名称、状态、有效字节数、每轮次数、三轮各自的总耗时（毫秒）和备注。以 `FileSlice` 为例，三轮总耗时分别为 98、98、99 ms，每轮执行 16 次，单次耗时的中位数为 98 ÷ 16 = 6.125 ms。计时包含函数调用和循环，不含校验、显示和日志写入。

每项结束后，程序都会写入 `PAKLOG.s` 并读回校验。测试期间按 Esc，程序将在当前项目完成后停止。日志末尾的 `RUN` 表示测试仍在进行，`STOP` 表示提前退出，`DONE` 表示全部完成。若某项出现 `ERR`，备注会标明出错阶段。为保留本次记录，请先切换至其他应用并将目录导回电脑，再开始下一次测试。

在仓库根目录使用 Python 3.12 运行以下命令。第一条复算仓库中的两份日志，第二条可指定一份或两份导出的日志。日志不包含机型和固件版本，跨设备比较时需单独记录这两项信息。

```sh
python results.py
python results.py SCLOG.s PAKLOG.s -o my-results.md
python pack.py --help
```

[完整复算结果](../../RESULTS.md#pakbench) 中的 MB/s 按原始字节数折算，1 MB/s 为每秒 1000000 字节。图片项目的字节数字段为零，结果以每秒解码次数表示，不含屏幕绘制时间。

## 项目对照

| 项目 | 测量内容 |
| --- | --- |
| S02、S12、L06 / L16 × S02 / S12 | 16 KiB 单个 String 或四项列表，比较类型、长度、次序及全部单元 |
| PlusText、WriteText | 两段各 4 KiB 普通文本，一次加号或预分配后两次覆写 |
| PlusNUL、WriteNUL、BitJoin | 改用各自以零开头的两段数据，BitJoin 使用 REPLACE、BITXOR、ROTATE 和 BITOR |
| Cross | 从字节偏移 14336 开始取 4096 字节，读两个文件再覆写 |
| BytesLoop、FileSlice | 从字节偏移 4096 开始取 4096 字节，逐字节合并和读页后切片 |
| Slice、MID、ListItem | 同样的 4 KiB 输出，事先把页或列表读进内存 |
| OddSlice | 已缓存的错位页，从原始偏移 4097 取 4096 字节 |
| PNG / JPG 的 file、mem、list | 原图片文件、已读入的 String、已读入的 List，计到解出 GROB |
| Lo / Hi 的 raw、fileG、memG | 读原始 String、读 PNG 封装文件到 GROB、从内存 PNG 到 GROB |
| take、memS、fileS | 预解码图转回 String、从内存 PNG 到 String、从封装文件到 String |

## 源码与构建

[PakBench.ppl](PakBench.ppl) 为完整源码。[build.py](build.py) 负责生成测试图、文件头和数据样本。伪随机数使用固定种子，便于复现相同的测试数据。在本目录执行以下命令，生成文件保存在 `dist/`，不会覆盖下载包。

```sh
python -m pip install Pillow==10.4.0
python build.py --compiled
```

`templates/` 包含空白应用和 Main 模板。使用 `--compiled` 时，构建脚本会先核对 `evidence/PakBench.hpappprgm` 中的源码。修改程序后，先用 `python build.py` 生成源码包，再在计算器上检查 Main。

PakBench 和各目录中的 `demo.ppl` 均通过了 `20250915` 和 `20260909-backdoorfix` 的离线 PPL 编辑器检查。真机计时使用的是 PakBench。
