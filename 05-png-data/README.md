# 05 · 用一行 PNG 存 4096 个 16 位数

既然能把内存里的 PNG 解到 GROB，能不能把字库当图片压缩，等要用的时候再交给 Prime 解码？先试一个“中”字。它的编码是 `0x4E2D`，小端序写进文件是 `2D 4E`。把这两个字节掉个头，前面再放一个零，得到 RGB 像素 `00 4E 2D`。用 `GETPIX_P` 读这个像素，拿到的正好是原来的数。

## 从一个字扩到一整页

每个像素的红色通道留空，绿色放高八位，蓝色放低八位。一张 4096×1 的真彩色 PNG 就能存 4096 个数，也就是 8 KiB。这里每一位都要原样读回来，所以用无损 PNG。

准备两页同样大小的数据，`low` 有重复规律，`high` 用固定种子生成伪随机数。每页存两份，`.s` 直接用 String 封装，`.p` 先压成 PNG，再按 [图片解码这节](../04-image-decode/) 的方法加上标记和 String 头。

| 样本 | 直接存 String | PNG 封装后 |
| --- | ---: | ---: |
| 有重复规律 | [low.s](low.s) · 8202 B | [low.p](low.p) · 276 B |
| 伪随机 | [high.s](high.s) · 8202 B | [high.p](high.p) · 9760 B |

两组原文都只有 8192 字节，直接存 String 要多出 8 字节头和 2 字节尾。换成 PNG，规律页压到 276 字节，随机页却比原来大了 1558 字节。要估算自己的字库能省多少空间，最好先抽几页打包看看。

## 图解出来了，数据怎么取？

把表里的四个文件放进空白应用目录，复制 [demo.ppl](demo.ppl) 到 Main 并检查。先试 `ReadWord(0)` 和 `ReadWord(1)`，前两个像素的值应该分别是 0 和 65535。读一个值用 `GETPIX_P(G8,i,0)`，需要普通实数时再用 `B→R`。像素坐标从 0 开始，String 的下标从 1 开始。

再运行 `CheckPage(0)` 和 `CheckPage(1)`，分别检查规律页和伪随机页。程序用 `CHAR(MAKELIST(GETPIX_P(G8,i,0),i,0,4095))` 把整行转回 String，逐个和原文比较，全部相同才返回 1。换成更短的页时，终点也要改成图宽减一。

## 大头花在解图还是取数？

[PakBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip) 把过程拆开测了一遍。先停在 GROB，接着拿已经解好的图单测读像素，最后再从头到尾各跑一遍。

| 各 8 KiB 原文 | 重复规律数据 | 伪随机数据 |
| --- | ---: | ---: |
| 原始 String 文件大小 | 8202 B | 8202 B |
| PNG 封装后大小 | 276 B | 9760 B |
| 直接读原始 String | 4.2 ms | 10.4 ms |
| 读 PNG 封装文件到 GROB | 5.632 ms | 63 ms |
| 内存 PNG 到 GROB | 4.565 ms | 40 ms |
| 从 GROB 取回整个 String | 175 ms | 174 ms |
| 内存 PNG 到 String | 205 ms | 218 ms |
| 读 PNG 封装文件到 String | 215 ms | 228 ms |

**规律页从内存解到 GROB 用了 4.565 ms，光把 4096 个数取回来就要 175 ms。** 随机页解图用时涨到 40 ms，读像素却还是 174 ms。两张图的大小和内容差得多，但转回 String 时都得取 4096 个像素。

从文件读到完整 String，规律页用了 215 ms，直接读原始 String 只用 4.2 ms。只查几个地图格子时，可以把图留在 GROB 里反复取值，省掉整页转换。示例里的 `ReadWord` 为了能单独调用，每次都会重新读图，连续查值时把读图那句移到循环外就行。

表里每行单独计时，最后两行是完整过程的实测值。两个原始 String 文件一样大，直接读取却分别用了 4.2 和 10.4 ms，这份日志还看不出原因。[查看三轮原始记录](../03-afiles-list/PAKLOG.s) · [复算结果](../RESULTS.md#pakbench)

## 换成自己的数据

下面的命令在仓库根目录运行。第二行把 `low.s` 的头尾去掉，取回 8192 字节原文。如果手头已经有原始文件 `page.bin`，跳过第二行即可。

```sh
python -m pip install Pillow==10.4.0
python -c "from pathlib import Path; Path('page.bin').write_bytes(Path('05-png-data/low.s').read_bytes()[8:-2])"
python pack.py string page.bin -o page.s
python pack.py words page.bin -o page.p
```

`words` 接收一页 1 至 4096 个小端整数，即 2 至 8192 个字节，长度要是偶数。生成的 `page.p` 已经带图片标记和 String 封装，可以直接读到 GROB。文件大时先拆成小页，需要按编号取图的话可以再用 [List](../03-afiles-list/) 打包，注意每一页只封装一次。
