# PakBench · 36 项资源读写测试

**[下载 PakBench.hpappdir.zip](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip)**，解压后用 HP Connectivity Kit 传入整个 `PakBench.hpappdir` 文件夹。按 Enter 开始，跑完用左右键翻页，Enter 换单位，Esc 退出。若打开只有一张白页，在该应用里按 Shift + 1 进入 Main，点一下“检查”，退出后重新打开。

## 看成绩时，先留意这几行

[这份日志](../PAKLOG.s) 来自 HP Prime G1 真机，固件 `20260909-backdoorfix`。36 项跑完，35 项通过。另一项是 `PlusNUL`，两段以零开头的 String 加起来应有 4096 个单元，实际长度为 0。于是程序记下 `DIFF len 0/4096`，跳过这项计时，继续测另外两种拼法。

| 想知道什么 | 看哪几行 | 详细过程 |
| --- | --- | --- |
| 提前读一整页值不值 | `BytesLoop` 和 `FileSlice` 都包含读取，`Slice` 已经拿到了页 | [读文件和页内取数](../../01-afiles-string/#页内偏移) |
| 拼接时零值会不会丢 | `PlusNUL`、`WriteNUL`、`BitJoin` | [两段二进制数据怎么拼](../../02-string-overwrite/) |
| 哪些文件头能读 | `S02`、`S12` 和四组 `L06`、`L16` | [List 文件布局](../) |
| 把图片装进 List 会不会更慢 | `file`、`mem`、`list` 都计到 GROB，只有第一项读文件 | [PNG 和 JPEG 对照](../../04-image-decode/) |
| 把 PNG 还原成 String 到底要多久 | `memG` 只测解图，`take` 单测取数，`fileS` 才是从文件到 String | [PNG 存数据](../../05-png-data/) |

## 怎样复算

每项先校验结果，预热后选定每轮循环次数，再正式跑三轮。每行日志依次是名称、状态、有效字节数、每轮次数、三轮各自的总毫秒和备注。比如 `FileSlice` 的三轮总时间是 98、98、99 ms，每轮 16 次，所以一次是 98 ÷ 16 = 6.125 ms。计时包含调用和循环，校验、显示和写日志放在计时外。

每项结束都会写入并读回核对 `PAKLOG.s`。按 Esc 可以在当前项目结束后停下来。日志尾的 `RUN` 表示运行中保存，`STOP` 表示提前退出，`DONE` 表示全部结束。若看到 `ERR`，备注里会标出出错阶段。要留成绩，先切到别的应用，把目录导回电脑再开始下一次测试。

在仓库根目录用 Python 3.12 执行下列命令。第一行复算仓库里的两份日志，第二行可以换成自己导出的文件，也能只传一份。日志不记录机型和固件，比较不同机器时记得另写下来。

```sh
python results.py
python results.py SCLOG.s PAKLOG.s -o my-results.md
python pack.py --help
```

[完整复算结果](../../RESULTS.md#pakbench) 的 MB/s 按原始字节数折算，1 MB/s 是每秒 1000000 字节。图片项目的字节数字段填零，按每秒解码次数报告，不含画到屏幕上的时间。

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

## 自己改程序

[PakBench.ppl](PakBench.ppl) 是完整源码。[build.py](build.py) 生成测试图、文件头和样本，伪随机种子固定，换台机器也能用同样的数据。在本目录运行下面两行，结果放到 `dist/`，不会覆盖下载包。

```sh
python -m pip install Pillow==10.4.0
python build.py --compiled
```

`templates/` 里是空白应用和 Main 模板。`--compiled` 会先核对 `evidence/PakBench.hpappprgm` 中的源码。修改过程序后用 `python build.py` 生成源码包，再到计算器上检查 Main。PakBench 和各目录里的 `demo.ppl` 都通过了 `20250915` 和 `20260909-backdoorfix` 的离线 PPL 编辑器检查，真机计时用的是测速程序。
