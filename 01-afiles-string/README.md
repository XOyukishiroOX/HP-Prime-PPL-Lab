# 01 · AFiles 直接读 String

在 G1 上查一次 `zhongguo`，原版 SuperChinese 要用将近 3 秒。顺着查词代码往下看，光是筛选以 `zhong` 开头的双字词，就要分 126 次去读词库，每次只取 3 个字节。如果把一组词一次读进来呢？`AFilesB` 返回的是字节列表，读完还得转成 String。先测测时间都花在了哪一步。

## 先把读文件和转字符串分开测

[SCBench](SCBench/bench.ppl) 里做了两组对照。第一组只管读完，`brRaw` 每次用 `AFilesB` 读 4096 字节，读下一块时覆盖上一个列表。另一边用 `AFiles` 一次读出电脑上打包好的 String。两边读的是同样的内容，得到的对象类型不同。

第二组固定读 16 KiB，要求最后拿到的 String 逐个单元都一样。`brConvert` 先准备好足够长的目标串，再把每两个字节按小端序合并，调用 `CHAR` 写入。8192 个数，这个循环就要跑 8192 遍。

| SCBench 项目 | AFilesB | AFiles | 耗时比 |
| --- | ---: | ---: | ---: |
| 只读 16 KiB | 94.50 ms | 5.263 ms | 17.95× |
| 只读 32 KiB | 191 ms | 9.364 ms | 20.40× |
| 只读 64 KiB | 411 ms | 17.667 ms | 23.26× |
| 读 16 KiB，最后得到相同的 String | 2593 ms | 5.350 ms | 484.67× |

单看 16 KiB 的读入，差了 17.95 倍。加上合并字节的循环，原来的 94.5 ms 变成了 2593 ms，另一边还是 5 ms 左右。**484.67 倍是两边都拿到 String 时的差距。** 如果程序本来就需要字节列表，前面三行更有参考价值。

## 电脑上怎样写一个 Prime 能认的 String

先做个只有 18 字节的文件 [demo.s](demo.s)。里面依次放“中”、0、65535 和“国”，特意把零夹在中间，看看后面的内容还能不能读到。

```text
FF FF 02 00   04 00 00 00   2D 4E 00 00 FF FF FD 56   00 00
对象头        四个单元       16 位小端数据             结束符
```

| 文件偏移 | 长度 | 用法 |
| --- | ---: | --- |
| 0 | 4 B | 本例用 `FF FF 02 00`，也实测过 `FF FF 12 00` |
| 4 | 4 B | 小端无符号整数，记录 16 位单元个数 |
| 8 | 2 × n B | 原始内容，内部的 `00 00` 也占一个单元 |
| 8 + 2 × n | 2 B | 末尾的 `00 00`，不计入 n |

把 `demo.s` 放到一个空白应用的目录里，将 [demo.ppl](demo.ppl) 贴进 Main，检查后运行 `ReadWords()`。预期返回 `{4,20013,0,65535,22269}`，开头的 4 是长度。代码里真正读文件的只有 `s:=AFiles("demo.s");` 一句，之后用 `s[1]` 取一个数，`s(1,4)` 取一段 String。

在仓库根目录运行下面三行就可以复现。第一行写出 8 字节的原始数据，接下来分别试两种文件头。

```sh
python -c "from pathlib import Path; Path('words.bin').write_bytes(bytes.fromhex('2d4e 0000 ffff fd56'))"
python pack.py string words.bin -o output.s
python pack.py string words.bin -o other.s --string-head 12
```

`output.s` 和样本逐字节相同。`.s` 是这里用的后缀名。若原文长度是奇数，打包时会在末尾补一个零字节，读回来就分不清这个零是不是原来就有的了。需要精确还原时，把原始字节数另存在索引里。

## 页内偏移

`AFiles` 一次还原整个对象。要是只想取文件中间的 4 KiB，先把整页读进来划算吗？第二轮测试把原始文件按 16 KiB 分页，从页内偏移 4096 开始取 4096 字节，要求最后得到相同的 String。

| 同样取出 4 KiB String | 单次耗时 |
| --- | ---: |
| AFilesB 读 4 KiB，循环合并字节 | 651 ms |
| AFiles 读 16 KiB，再切片 | 6.125 ms |
| 已在内存中，直接切片 | 0.510 ms |
| 已在内存中，MID | 0.545 ms |
| 已在内存中，从 List 取第 2 项 | 0.517 ms |

即便多读了 12 KiB，整页读完再切一次只用了 6.125 ms，和逐字节合并相比快了 **106.29 倍**。如果接下来取的内容还在这一页，复用刚读进来的 String 就行，后面三行测的都是数据已经在内存里的情况。

文件偏移从 0 开始，String 下标从 1 开始，每个单元占两个字节。偏移和长度都是偶数时，起点是 `offset/2+1`，长度是 `length/2`。下面按每页 16 KiB 换算。

| 要读的范围 | PPL 表达式 |
| --- | --- |
| 页内字节 4096 至 8191 | `page(2049,2048)` 或 `MID(page,2049,2048)` |
| 页尾 2048 字节 | `page(7169,1024)` |
| 下一页开头 2048 字节 | `nextPage(1,1024)` |

偏移是奇数时，PakBench 另外存了一份从原文件第 2 个字节开始的数据。原来的偏移 4097 在这份页里正好是 4096，`OddSlice` 从缓存中取 4 KiB 用了 0.586 ms，代价是多存近一倍数据。碰到跨页读取，还得把两页各取出一段，[下一节试了三种拼法](../02-string-overwrite/)。

## 在自己的机器上试

- [SCBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCBench.hpappdir.zip) 的 `Read16K` 和 `ToStr16K` 对应第一张表，[SCLOG.s](SCLOG.s) 是 G1 的原始日志。
- [PakBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip) 的 `BytesLoop` 到 `OddSlice` 对应页内取数，[PAKLOG.s](../03-afiles-list/PAKLOG.s) 里有每轮耗时。
- [SuperChinese 查词优化](SCBench/) 记录了怎样把每次读 3 字节改成按组取词，以及词库变大了多少。

两组都在 HP Prime G1、`20260909-backdoorfix` 上测得。每项先核对结果，预热后跑三轮，按单次耗时取中位数。[查看全部成绩](../RESULTS.md)
