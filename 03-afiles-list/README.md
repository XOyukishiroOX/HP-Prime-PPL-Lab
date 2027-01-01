# 03 · 一个文件里存多个 String

想确认一个包里的几段数据有没有读反，挑个位置写上编号就行。我把每一项的第一个单元都留成了 0，第二个单元依次写了 400、401、402、403。把下面四个包放进空白应用目录，[demo.ppl](demo.ppl) 贴进 Main，检查后运行 `ListOrder()`，应该能看到四行一样的 `{400,401,402,403}`。

| 样本 | List 前四字节 | 每一项的前四字节 | G1 整包读入 |
| --- | --- | --- | ---: |
| [l0602.pak](l0602.pak) | FF FF 06 00 | FF FF 02 00 | 5.300 ms |
| [l1602.pak](l1602.pak) | FE FF 16 00 | FF FF 02 00 | 5.316 ms |
| [l0612.pak](l0612.pak) | FF FF 06 00 | FF FF 12 00 | 5.350 ms |
| [l1612.pak](l1612.pak) | FE FF 16 00 | FF FF 12 00 | 5.300 ms |

表里那四个字节后面紧跟着元素个数，占四字节，小端序。接下来把几个 String 倒过来写进去，每一项自己的头和末尾两个零字节都要留着。算一下文件大小正好是 8 + 4 × (4096 + 10) = 16432 字节。

```text
FF FF 06 00   04 00 00 00   [第 4 项] [第 3 项] [第 2 项] [第 1 项]
```

从仓库根目录跑下面两条命令就能自己打包。这里拿两张图当普通二进制文件用，命令行里先写哪个文件，读出来它就是第一项。打包工具会给每个文件加上 String 头，传原始文件就行。

```sh
python pack.py list 04-image-decode/grid.png 04-image-decode/grid.jpg -o blocks.pak
python pack.py list 04-image-decode/grid.png 04-image-decode/grid.jpg --list-head 16 --string-head 12 -o alt.pak
```

用 `bag:=AFiles("blocks.pak");` 读回来，`bag(1)` 和 `bag(2)` 里分别装着两个文件的内容。要是想直接显示图片，还得加个标记，打包时换成 [images 模式](../04-image-decode/) 就行。

上面的小例子只看编号。想把每个单元都核对一遍，可以跑 [PakBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip)，它会连类型、长度和顺序一起检查。[PAKLOG.s](PAKLOG.s) 是我的记录，在仓库根目录执行 `python results.py 03-afiles-list/PAKLOG.s` 就能复算。
