# 03 · 用 AFiles 读取 List

将多张图片合并为一个文件时，如果每张图片长度不同，通常需要另存一张偏移表，记录各项的起点和长度。在确认 [AFiles 可以还原 String](../01-afiles-string/) 后，下一步是将每张图片封装成独立的 String，再组成一个 List。读入文件后即可按编号取图。

## List 的文件布局与元素顺序

测试样本由四段各 4 KiB 的数据组成。每段的第一个单元均为 0，第二个单元分别为 400、401、402、403，用于识别各段在读入后的排列顺序。

文件开头是 4 字节的 List 标记，随后 4 字节按小端序记录元素个数。每个元素都保留独立的 String 头和末尾两个零字节。**文件中的元素按列表下标倒序存放，第 1 项写在最后。**

```text
FF FF 06 00   04 00 00 00   [第 4 项] [第 3 项] [第 2 项] [第 1 项]
```

包含头部和结束符在内，文件大小为 8 + 4 × (4096 + 10) = 16432 字节。将下表中的四个样本放入空白应用目录，把 [demo.ppl](demo.ppl) 复制到 Main，检查后运行 `ListOrder()`。预期返回四行相同的 `{400,401,402,403}`。

## 四种文件头组合的兼容性

电脑端打包程序默认使用的 String 头为 `FF FF 02 00`，而 G1 写出的两份测试日志均以 `FF FF 12 00` 开头。考虑到 List 也有两种文件头，测试保持数据内容不变，将两种外层 List 头与两种内层 String 头交叉组合。

| 样本 | List 前四字节 | 每一项的前四字节 | G1 整包读入 |
| --- | --- | --- | ---: |
| [l0602.pak](l0602.pak) | FF FF 06 00 | FF FF 02 00 | 5.300 ms |
| [l1602.pak](l1602.pak) | FE FF 16 00 | FF FF 02 00 | 5.316 ms |
| [l0612.pak](l0612.pak) | FF FF 06 00 | FF FF 12 00 | 5.350 ms |
| [l1612.pak](l1612.pak) | FE FF 16 00 | FF FF 12 00 | 5.300 ms |

`ListOrder()` 只核对各段的编号，[PakBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip) 还检查列表类型、元素个数、各项长度和全部 8192 个单元的内容。四种组合均通过校验，整包读取耗时为 5.300 至 5.350 ms。

作为对照，将同样的 16 KiB 数据存为单个 String，使用 `02` 头时读取耗时为 5.722 ms，使用 `12` 头时为 5.400 ms。这组结果可以确认四种组合在本次测试环境中均可读，尚不足以判断哪种文件头更快，也无法确定其他标志位的含义。

## 按下标取项与字符串切片

资源包载入内存后，`bag(2)` 返回第二段数据。取出同一段 4 KiB 数据，从 List 取项耗时 0.517 ms，从 String 直接切片耗时 0.510 ms，使用 `MID` 耗时 0.545 ms。三项均不含首次读取文件的时间。

三种方式的耗时接近，选择主要取决于数据的组织方式。等长记录可直接按下标计算偏移，长度不一的图片用 List 存放则可省去单独的偏移表。由于 `AFiles` 一次载入整个对象，图片较多时可以按章节或场景分包。

## 生成 List 文件

在仓库根目录运行以下命令，分别使用两组文件头打包。输入文件在命令行中的顺序就是读取后的列表顺序。[pack.py](../pack.py) 为每一项添加 String 头，再按倒序写入文件。

```sh
python pack.py list 04-image-decode/grid.png 04-image-decode/grid.jpg -o blocks.pak
python pack.py list 04-image-decode/grid.png 04-image-decode/grid.jpg --list-head 16 --string-head 12 -o alt.pak
```

执行 `bag:=AFiles("blocks.pak");` 后，`bag(1)` 和 `bag(2)` 分别返回两个原始文件的内容。若要将列表项直接赋给 GROB 解码，还需在打包时添加图片标记。[下一节](../04-image-decode/) 使用相同的两张图片验证这一方法。

[PakBench 源码和项目对照](PakBench/) · [G1 真机日志](PAKLOG.s) · [全部结果](../RESULTS.md#pakbench)
