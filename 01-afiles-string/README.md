# 01 · 直接读出 16 位数据

将 [demo.s](demo.s) 放进空白应用目录，把 [demo.ppl](demo.ppl) 粘进 Main。检查后运行 `ReadWords()`，预期返回 `{4,20013,0,65535,22269}`。第一个数是长度，后四个数依次是“中”、零、65535 和“国”。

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

从仓库根目录运行，先生成原始数据再打包。

```sh
python -c "from pathlib import Path; Path('words.bin').write_bytes(bytes.fromhex('2d4e 0000 ffff fd56'))"
python pack.py string words.bin -o output.s
python pack.py string words.bin -o other.s --string-head 12
```

`output.s` 与样本逐字节相同。奇数长度的原始内容要在末尾填一个零字节，单凭填充后的 String 无法判断原文是否以零结尾，需要在索引里保存原始字节数。`.s` 只是命名习惯。

## 页内偏移

当字节偏移和长度都是偶数时，PPL 起点等于 `offset/2+1`，单元数等于 `length/2`。`s[i]` 直接得到第 i 个单元的数值，`s(i,n)` 返回 n 个单元组成的 String。对 16 KiB 页做一遍换算：

| 要读的范围 | PPL 表达式 |
| --- | --- |
| 页内字节 4096 至 8191 | `page(2049,2048)` 或 `MID(page,2049,2048)` |
| 页尾 2048 字节 | `page(7169,1024)` |
| 下一页开头 2048 字节 | `nextPage(1,1024)` |

频繁从奇数偏移取数据时，可以在电脑端再存一份从原始字节 1 开始的页。取偏移 4097 的 4096 字节，就从这份页的偏移 4096 开始切。PakBench 的 `OddSlice` 测到 0.586 ms，已提前读好错位页，代价是多存近一倍数据。跨页见 [02](../02-string-overwrite/)。

## 复现

[SCLOG.s](SCLOG.s) 是 G1 真机的原始输出。运行 `python results.py 01-afiles-string/SCLOG.s` 查看三轮中位数。[SCBench](SCBench/) 的 `brRaw` 逐块读入字节列表，`brConvert` 才把每两个字节合成一个单元。对照时分清要的是字节列表还是 String。
