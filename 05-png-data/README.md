# 05 · 用一行 PNG 保存 4096 个 16 位数

这里有两组文件，名字里带 `low` 的那组有重复规律，`high` 那组基本是随机数。每组的 `.s` 和 `.p` 装的是同样的 4096 个数，前者直接存 String，后者先压成 PNG。把 [low.p](low.p)、[low.s](low.s)、[high.p](high.p)、[high.s](high.s) 放进空白应用目录，[demo.ppl](demo.ppl) 贴进 Main，检查后就能试了。

- `ReadWord(0)` 和 `ReadWord(1)` 分别取第一个、第二个像素，预期为 0 和 65535。示例每次调用会重新读图，连续查值时只需读一次。
- `CheckPage(0)` 检查规律页，`CheckPage(1)` 检查伪随机页。每次比较 4096 个单元，全部相同返回 1。

## 如何映射

拿“中”字试一下。按小端序存下来是 `2D 4E`，写到 RGB 里就得把这两个字节掉个头，前面再补个零，变成 `00 4E 2D`。用 `GETPIX_P(G8,i,0)` 读回来正好是 `0x4E2D`，需要普通实数时可以再用 `B→R`。记得像素坐标从 0 开始，String 下标从 1 开始。

要恢复整页，用 `CHAR(MAKELIST(GETPIX_P(G8,i,0),i,0,4095))`。这个表达式针对宽 4096 的样本，更短的页应把终点换成宽度减一。

## 自己打包

如果你手头已经有原始数据，把它存成 `page.bin` 就可以跳过第二行了。第二行是给想用现成样本试一下的朋友准备的，把 `low.s` 的 8 字节头和 2 字节尾去掉，就拿到了原来的 8192 字节。

```sh
python -m pip install Pillow==10.4.0
python -c "from pathlib import Path; Path('page.bin').write_bytes(Path('05-png-data/low.s').read_bytes()[8:-2])"
python pack.py string page.bin -o page.s
python pack.py words page.bin -o page.p
```

`words` 只接收一页 1 至 4096 个小端整数，即 2 至 8192 个字节，要求长度为偶数。采用无损 RGB PNG，生成文件已带图片标记和原生 String 封装，可直接读到 GROB。较大文件可以拆成多页。

## 怎么选

| 样本 | 原始 String | PNG 封装 | 读文件到 GROB | 读文件还原为 String |
| --- | ---: | ---: | ---: | ---: |
| low，重复规律 | 8202 B | 276 B | 5.632 ms | 215 ms |
| high，固定种子伪随机 | 8202 B | 9760 B | 63 ms | 228 ms |

同样是 8 KiB，一份压完只剩 276 字节，另一份居然比原来还大。更费时间的是把 4096 个像素取回来再拼成 String，光这一步就用了 174 至 175 ms。如果只是查其中几个数，留在 GROB 里直接取就好了。

[各阶段耗时](../RESULTS.md#pakbench) · 下载 [PakBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip) 自己测
