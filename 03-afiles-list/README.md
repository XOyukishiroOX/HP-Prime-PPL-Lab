# 03 · 一个文件里存多个 String

把这里四个 `.pak` 文件放进空白应用目录，复制 [demo.ppl](demo.ppl) 到 Main，检查后运行 `ListOrder()`。预期返回四行相同的 `{400,401,402,403}`。这些值是每项的第二个单元，首个单元特意留为零。

| 样本 | List 前四字节 | 每一项的前四字节 | G1 整包读入 |
| --- | --- | --- | ---: |
| [l0602.pak](l0602.pak) | FF FF 06 00 | FF FF 02 00 | 5.300 ms |
| [l1602.pak](l1602.pak) | FE FF 16 00 | FF FF 02 00 | 5.316 ms |
| [l0612.pak](l0612.pak) | FF FF 06 00 | FF FF 12 00 | 5.350 ms |
| [l1612.pak](l1612.pak) | FE FF 16 00 | FF FF 12 00 | 5.300 ms |

文件头再跟一个 32 位小端元素数，然后按逆序写入每个完整的 String 记录，包括各自的头和尾部两个零字节。这四个包每个都是 8 + 4 × (4096 + 10) = 16432 字节。

```text
FF FF 06 00   04 00 00 00   [第 4 项] [第 3 项] [第 2 项] [第 1 项]
```

下面的命令以两张图片的原始文件为普通二进制块做演示，顺序与命令行一致。每个输入都会包一层 String，已经包装过的文件再传进去会多一层头。

```sh
python pack.py list 04-image-decode/grid.png 04-image-decode/grid.jpg -o blocks.pak
python pack.py list 04-image-decode/grid.png 04-image-decode/grid.jpg --list-head 16 --string-head 12 -o alt.pak
```

用 `bag:=AFiles("blocks.pak");` 读入后，`bag(1)` 和 `bag(2)` 返回原始内容组成的 String。要直接交给 GROB 解码，请用 [04 的 images 模式](../04-image-decode/) 加上图片标记。

[PakBench](PakBench/) 的测试比小例子更严格，会核对每项类型、长度和每一个 16 位单元。[PAKLOG.s](PAKLOG.s) 是原始真机记录，运行 `python results.py 03-afiles-list/PAKLOG.s` 可复算。
