# 03 · AFiles 直接读 List

把几十张图拼成一个大文件很容易，麻烦的是以后要找第 12 张。每张图的大小都不一样，得另存一张偏移表，取图前还要先查起点和长度。既然 [AFiles 能还原 String](../01-afiles-string/)，试着让它一次还原一整个 List，就可以直接按编号取了。

## 先确认四段数据的顺序

用四段各 4 KiB 的数据试。每段的第一个单元都是 0，第二个单元分别写入 400、401、402、403。这样哪怕读出来的长度都对，顺序反了也能一眼看出来。

文件开头用 4 字节标记，接下来 4 字节是小端的元素个数。每项都保留自己的 String 头和末尾两个零字节。**要让第 1 项出现在列表开头，它在文件里得放在最后。**

```text
FF FF 06 00   04 00 00 00   [第 4 项] [第 3 项] [第 2 项] [第 1 项]
```

算上这些头尾，整个文件是 8 + 4 × (4096 + 10) = 16432 字节。把下面四个包放进空白应用目录，将 [demo.ppl](demo.ppl) 贴进 Main，检查后运行 `ListOrder()`，预期四行都是 `{400,401,402,403}`。

## 为什么做了四个包

电脑打包时用的 String 头是 `FF FF 02 00`，G1 写出的两份测速日志开头却都是 `FF FF 12 00`。List 也有两种头，于是保持内容相同，交叉搭配外层 List 头和内层 String 头，看看哪几种组合能读。

| 样本 | List 前四字节 | 每一项的前四字节 | G1 整包读入 |
| --- | --- | --- | ---: |
| [l0602.pak](l0602.pak) | FF FF 06 00 | FF FF 02 00 | 5.300 ms |
| [l1602.pak](l1602.pak) | FE FF 16 00 | FF FF 02 00 | 5.316 ms |
| [l0612.pak](l0612.pak) | FF FF 06 00 | FF FF 12 00 | 5.350 ms |
| [l1612.pak](l1612.pak) | FE FF 16 00 | FF FF 12 00 | 5.300 ms |

小例子只挑出编号看顺序，[PakBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip) 还会检查列表类型、项数、每项长度，以及全部 8192 个单元。四种组合都通过了，读一整包花了 5.300 至 5.350 ms。作为对照，把同样的 16 KiB 存成一个 String，`02` 头用了 5.722 ms，`12` 头用了 5.400 ms。几组结果很接近，没必要为了这点时间去换头。这里能确认的是这四种组合都可读，其他标志位的含义还没逐个验证。

## 按编号取一段，能省多少时间？

包读进内存以后，`bag(2)` 就能取出第二段。拿同一份 4 KiB 数据再试一次，直接从 List 取项用 0.517 ms，从已经读好的大 String 切一段用 0.510 ms，`MID` 用 0.545 ms。这三项都没算第一次读文件的时间。

如果每段长度都固定，拿下标算偏移就很方便。像图片这样每段长短不同的数据，List 可以省掉那张偏移表。不过 `AFiles` 还是会把整包读进内存，图片多时可以按章节或场景拆开。

## 自己做一个包

在仓库根目录运行下面两条命令，分别用两组头打包。输入的是原始文件，命令行里排在最前面的就是第 1 项。[pack.py](../pack.py) 会给每一项加上 String 头，再倒序写入。

```sh
python pack.py list 04-image-decode/grid.png 04-image-decode/grid.jpg -o blocks.pak
python pack.py list 04-image-decode/grid.png 04-image-decode/grid.jpg --list-head 16 --string-head 12 -o alt.pak
```

执行 `bag:=AFiles("blocks.pak");` 后，`bag(1)` 和 `bag(2)` 得到的是两个原始文件的内容。如果想让 GROB 直接解码，还要加个图片标记，[下一节](../04-image-decode/) 用同样两张图试了这个写法。

[PakBench 源码和项目对照](PakBench/) · [G1 真机日志](PAKLOG.s) · [全部结果](../RESULTS.md#pakbench)
