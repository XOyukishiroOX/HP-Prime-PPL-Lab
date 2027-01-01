# 01 · 直接读出 16 位数据

我在 [demo.s](demo.s) 里放了四个数，特意把 0 和 65535 夹在“中”和“国”之间，看看中间有零会不会把后面的字弄丢。把文件放进空白应用目录，[demo.ppl](demo.ppl) 里的代码贴进 Main，检查后跑一下 `ReadWords()`。如果看到 `{4,20013,0,65535,22269}`，开头的 4 是长度，后面四个数就都读回来了。

## 一个 18 字节的例子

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

想自己做一份的话，在仓库根目录跑下面三行。第一行写出原始的 8 个字节，后面两行分别试两种头。

```sh
python -c "from pathlib import Path; Path('words.bin').write_bytes(bytes.fromhex('2d4e 0000 ffff fd56'))"
python pack.py string words.bin -o output.s
python pack.py string words.bin -o other.s --string-head 12
```

`output.s` 和这里的样本逐字节相同，`.s` 这个后缀是我随手起的。要留意的是奇数长度，打包时会在末尾补一个零字节，读回来就分不清这个零是不是原来就有的了。我的做法是把原始字节数另记在索引里。

## 页内偏移

下标这里很容易差一位。文件偏移从 0 开始，String 从 1 开始，一个单元又占两个字节，所以偏移和长度都是偶数时，起点要算成 `offset/2+1`，长度是 `length/2`。取单个数用 `s[i]`，取一段 String 用 `s(i,n)`。拿 16 KiB 一页来算，常用的几种情况放在下面。

| 要读的范围 | PPL 表达式 |
| --- | --- |
| 页内字节 4096 至 8191 | `page(2049,2048)` 或 `MID(page,2049,2048)` |
| 页尾 2048 字节 | `page(7169,1024)` |
| 下一页开头 2048 字节 | `nextPage(1,1024)` |

要是经常碰到奇数偏移，可以多存一份从原文件第 2 个字节开始的数据。比如原来要从偏移 4097 取 4096 字节，换到这一份就从偏移 4096 开始取。PakBench 的 `OddSlice` 测出来是 0.586 ms，这份数据已经读进内存了。好处是切起来方便，代价是文件差不多得存两份。[跨页怎么拼](../02-string-overwrite/)

## 想自己测一下？

跑一下 [SCBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCBench.hpappdir.zip)，看 `Read16K` 和 `ToStr16K` 这两行。前者读出字节列表就停了，后者还要把字节两两合并成 String。对应的函数是 [brRaw 和 brConvert](SCBench/bench.ppl)。想试试改过的输入法可以直接下 [SCFast](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCFast.hpappdir.zip)。

[SCLOG.s](SCLOG.s) 是我的 G1 跑出来的记录，在仓库根目录执行 `python results.py 01-afiles-string/SCLOG.s` 就能复算。
