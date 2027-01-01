# 05 · 用一行 PNG 保存 4096 个 16 位数

把 [low.p](low.p)、[low.s](low.s)、[high.p](high.p)、[high.s](high.s) 和 [demo.ppl](demo.ppl) 配合使用。将四个数据文件传进空白应用目录，代码放到 Main 并检查。

- `ReadWord(0)` 和 `ReadWord(1)` 分别取第一个、第二个像素，预期为 0 和 65535。示例每次调用会重新读图，连续查值时只需读一次。
- `CheckPage(0)` 检查规律页，`CheckPage(1)` 检查伪随机页。每次比较 4096 个单元，全部相同返回 1。

## 如何映射

假设原始数据按小端序排列，前两个字节为 `2D 4E`。写入 RGB 像素时依次填 `00 4E 2D`，解码后像素值就是 `0x4E2D`。读取一个值用 `GETPIX_P(G8,i,0)`，需要普通实数时可再用 `B→R`。像素坐标从 0 开始，String 下标从 1 开始。

要恢复整页，用 `CHAR(MAKELIST(GETPIX_P(G8,i,0),i,0,4095))`。这个表达式针对宽 4096 的样本，更短的页应把终点换成宽度减一。

## 自己打包

下面从示例的原始 String 文件中去掉 8 字节头和 2 字节尾，取回 8192 字节，再分别生成两种封装。自己的二进制原文可以直接从第三行开始。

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

规律页的压缩效果很好，伪随机页反而变大。拿到 GROB 后如果只需要个别像素，可以省去整页转回 String 的循环。以本次 G1 真机数据为例，单这一步就要 174 至 175 ms。[原始结果与各阶段耗时](../RESULTS.md#pakbench)
