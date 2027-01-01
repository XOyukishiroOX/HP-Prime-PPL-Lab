# 01 · AFiles 原生反序列化与 String 读取

HP Prime G1 上，原版 SuperChinese 查询 `zhongguo` 的单次耗时为 2793 ms。检查查词流程发现，仅筛选以 `zhong` 开头的双字词就要调用 126 次 `AFilesB`，每次读取 3 字节。改为整组读取可以减少调用次数，但 `AFilesB` 返回的是字节列表，后续转换为 String 也需要时间。

## 文件读取与字节转换

[SCBench](SCBench/bench.ppl) 将两部分开销分开测量。第一组只计读取时间。`brRaw` 每次用 `AFilesB` 读取 4096 字节，下一次读取时覆盖原列表。另一种方式是在电脑端预先将相同的数据封装为 Prime 的原生 String 文件，由 `AFiles` 一次读入并还原为 String。

第二组固定读取 16 KiB，要求两种方式得到的 String 逐个单元一致。`brConvert` 先分配目标字符串，再将每两个字节按小端序合并，用 `CHAR` 写入对应位置。转换 16 KiB 数据需要执行 8192 次循环。

| SCBench 项目 | AFilesB | AFiles | 耗时比 |
| --- | ---: | ---: | ---: |
| 只读 16 KiB | 94.50 ms | 5.263 ms | 17.95× |
| 只读 32 KiB | 191 ms | 9.364 ms | 20.40× |
| 只读 64 KiB | 411 ms | 17.667 ms | 23.26× |
| 读 16 KiB，最后得到相同的 String | 2593 ms | 5.350 ms | 484.67× |

只计读取时间，16 KiB 两组的耗时比为 17.95 倍。加入字节转换后，`AFilesB` 一组的耗时从 94.5 ms 增至 2593 ms，`AFiles` 一组仍在 5 ms 左右。**484.67 倍对应的是两种方式最终得到相同 String 的情况。** 对于直接使用字节列表的程序，前三行更有参考价值。

## String 文件格式

[demo.s](demo.s) 共 18 字节，依次存放“中”、0、65535 和“国”。在两个汉字之间插入零值，可以检验读取时是否会提前截断。

```text
FF FF 02 00   04 00 00 00   2D 4E 00 00 FF FF FD 56   00 00
对象头        四个单元       16 位小端数据             结束符
```

| 文件偏移 | 长度 | 用法 |
| --- | ---: | --- |
| 0 | 4 B | 本例采用 `FF FF 02 00`，`FF FF 12 00` 也通过了读取测试 |
| 4 | 4 B | 小端无符号整数，记录 16 位单元个数 |
| 8 | 2 × n B | 原始内容，内部的 `00 00` 也占一个单元 |
| 8 + 2 × n | 2 B | 末尾的 `00 00`，不计入 n |

将 `demo.s` 放入空白应用目录，把 [demo.ppl](demo.ppl) 复制到 Main，检查后运行 `ReadWords()`。预期返回 `{4,20013,0,65535,22269}`，首项表示长度。`s:=AFiles("demo.s");` 完成反序列化，之后可用 `s[1]` 读取单个数值，用 `s(1,4)` 截取一段 String。

在仓库根目录执行以下命令，先生成 8 字节的原始数据，再分别使用两种文件头打包。

```sh
python -c "from pathlib import Path; Path('words.bin').write_bytes(bytes.fromhex('2d4e 0000 ffff fd56'))"
python pack.py string words.bin -o output.s
python pack.py string words.bin -o other.s --string-head 12
```

生成的 `output.s` 与样本逐字节一致，`.s` 是本例采用的扩展名。若原始字节数为奇数，打包程序会在末尾补一个零字节。仅凭 String 长度无法区分补位和原始数据中的零，因此需要精确还原时，应在索引中另存原始字节数。

## 页内偏移

`AFiles` 每次还原整个对象。为比较局部读取的效率，第二轮测试将原始文件按 16 KiB 分页，从页内字节偏移 4096 处读取 4096 字节，两种方式最终生成相同的 String。

| 同样取出 4 KiB String | 单次耗时 |
| --- | ---: |
| AFilesB 读 4 KiB，循环合并字节 | 651 ms |
| AFiles 读 16 KiB，再切片 | 6.125 ms |
| 已在内存中，直接切片 | 0.510 ms |
| 已在内存中，MID | 0.545 ms |
| 已在内存中，从 List 取第 2 项 | 0.517 ms |

读取整页再切片比直接读取所需范围多读了 12 KiB，但总耗时只有 6.125 ms，速度是 `AFilesB` 读取后循环合并字节的 **106.29 倍**。后续访问同一页时可复用内存中的数据。表中后三项均不含首次读取时间。

文件偏移从 0 开始，String 下标从 1 开始，每个单元占 2 字节。当偏移和长度均为偶数时，切片起点为 `offset/2+1`，长度为 `length/2`。以 16 KiB 的页面为例，常用范围可按下表换算。

| 要读的范围 | PPL 表达式 |
| --- | --- |
| 页内字节 4096 至 8191 | `page(2049,2048)` 或 `MID(page,2049,2048)` |
| 页尾 2048 字节 | `page(7169,1024)` |
| 下一页开头 2048 字节 | `nextPage(1,1024)` |

为处理奇数偏移，PakBench 额外保存了一份从原文件第 2 个字节开始的数据。原始偏移 4097 对应这份数据的偏移 4096。`OddSlice` 从缓存中取出 4 KiB 用时 0.586 ms，代价是存储空间接近翻倍。跨页读取则需要分别截取两页中的数据，再[拼接两段 String](../02-string-overwrite/)。

## 测试程序与原始记录

- [SCBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCBench.hpappdir.zip) 的 `Read16K` 和 `ToStr16K` 分别测试读取与转换，原始记录见 [SCLOG.s](SCLOG.s)。
- [PakBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip) 的 `BytesLoop` 至 `OddSlice` 对应页内读取，原始记录见 [PAKLOG.s](../03-afiles-list/PAKLOG.s)。
- [SuperChinese 查词优化](SCBench/) 记录了从逐条读取改为分组读取的过程，以及词库大小的变化。

两组测试均在 HP Prime G1 上完成，固件为 `20260909-backdoorfix`。每项先校验结果，预热后计时三轮，将每轮总耗时折算为单次耗时后取中位数。[完整测试结果](../RESULTS.md)
