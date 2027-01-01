# 05 · 用 PNG 存储 16 位二进制数据

内存中的 PNG 可以直接解码到 GROB。将字库中的每个 16 位数映射为一个像素，就可以利用 PNG 的无损压缩保存数据，再通过 `GETPIX_P` 读取原值。以“中”字为例，编码 `0x4E2D` 按小端序存放为 `2D 4E`，对应的 RGB 像素为 `00 4E 2D`。读取该像素所得的颜色值恰好等于原编码。

## 像素映射与压缩效果

每个像素的红色通道固定为 0，绿色通道存放高 8 位，蓝色通道存放低 8 位。一张 4096×1 的真彩色 PNG 可存储 4096 个数，对应 8 KiB 的原始数据。

测试准备了两页等长数据。`low` 包含重复规律，`high` 使用固定种子生成伪随机数。每页保存两份，`.s` 直接封装为 String，`.p` 先编码为 PNG，再按[上一节](../04-image-decode/)的方法添加图片标记和 String 头。

| 样本 | 直接存 String | PNG 封装后 |
| --- | ---: | ---: |
| 有重复规律 | [low.s](low.s) · 8202 B | [low.p](low.p) · 276 B |
| 伪随机 | [high.s](high.s) · 8202 B | [high.p](high.p) · 9760 B |

两页原始数据均为 8192 字节，直接封装为 String 需额外写入 8 字节的头和 2 字节的结束符。采用 PNG 封装后，规律页缩小至 276 字节，伪随机页则比对应的 String 文件大 1558 字节。估算字库的压缩效果时，可以先选取有代表性的页面分别打包。

## 单个数值读取与整页还原

将表中的四个文件放入空白应用目录，把 [demo.ppl](demo.ppl) 复制到 Main 并检查。运行 `ReadWord(0)` 和 `ReadWord(1)`，前两个像素的预期值分别为 0 和 65535。读取单个值可用 `GETPIX_P(G8,i,0)`，需要普通实数时再用 `B→R` 转换。像素坐标从 0 开始，String 下标从 1 开始。

`CheckPage(0)` 和 `CheckPage(1)` 分别校验规律页和伪随机页。程序用 `CHAR(MAKELIST(GETPIX_P(G8,i,0),i,0,4095))` 将整行像素还原为 String，与原文逐个单元比较，全部相同才返回 1。若页面较短，循环终点应相应调整为图宽减一。

## PNG 解码与像素读取的耗时

[PakBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip) 先测量 PNG 解码到 GROB 的耗时，再单独测量读取全部像素并生成 String 的耗时。最后分别以内存和文件为起点，测量还原完整 String 的总耗时。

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

**规律页从内存解码到 GROB 只需 4.565 ms，从 GROB 还原整个 String 则需要 175 ms。** 伪随机页的解码时间增至 40 ms，整页转换时间为 174 ms。两份 PNG 的文件大小相差较大，但还原时都需要读取 4096 个像素。

从文件还原规律页的完整 String 耗时 215 ms，直接读取原始 String 只需 4.2 ms。若每次只查询少量数据，例如地图中的几个格点，可以将解码结果保留在 GROB 中，按坐标取值。为便于单独调用，示例中的 `ReadWord` 每次都会重新读取图片。连续查询时应将读图操作移至循环外。

表中各项独立计时，最后两行是完整流程的实测结果。两份原始 String 文件大小相同，直接读取的耗时分别为 4.2 ms 和 10.4 ms，现有日志无法确定差异的原因。[三轮原始记录](../03-afiles-list/PAKLOG.s) · [复算结果](../RESULTS.md#pakbench)

## 生成测试文件

在仓库根目录运行以下命令。第二条命令去除 `low.s` 的文件头和结束符，提取 8192 字节的原始数据。已有原始文件 `page.bin` 时可跳过此步。

```sh
python -m pip install Pillow==10.4.0
python -c "from pathlib import Path; Path('page.bin').write_bytes(Path('05-png-data/low.s').read_bytes()[8:-2])"
python pack.py string page.bin -o page.s
python pack.py words page.bin -o page.p
```

`words` 每次接收 1 至 4096 个按小端序存放的 16 位整数，即 2 至 8192 字节，字节数须为偶数。生成的 `page.p` 已包含图片标记和 String 头，可直接读入 GROB。较大的文件可先分页，再按需用 [List](../03-afiles-list/) 组织各页。每页只需封装一次。
