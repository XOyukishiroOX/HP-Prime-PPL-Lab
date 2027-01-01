# 04 · 从内存解码 PNG 和 JPEG

[上一节](../03-afiles-list/) 将图片文件作为 String 存入 List。要让 GROB 直接解码其中一项，关键在于 String 数据区开头的 8 个字节。打包时预先添加图片标记，取图时就可以省去临时文件的写入和读取。

示例只需一个数据文件 [pics.pak](pics.pak)。第一项为 PNG，第二项为 JPEG。以下代码将两项分别解码到 G1 和 G2，再将第一张图绘制到屏幕上。

```pascal
LOCAL pics;
pics:=AFiles("pics.pak");
G1:=pics(1);
G2:=pics(2);
BLIT_P(G0,0,0,G1);
```

也可将 [demo.ppl](demo.ppl) 复制到空白应用的 Main，检查后分别运行 `ShowPicture(1)` 和 `ShowPicture(2)` 查看 PNG 和 JPEG。按 Esc 后，程序返回图像尺寸并恢复 G8 原有的内容。

## PNG 和 JPEG 共用的图片标记

将 [grid.jpg](grid.jpg) 与打包后的 String 对照，跳过 String 本身的 8 字节对象头，可以看到数据区的开头。

```text
50 00 4E 00 47 00 00 00  FF D8 FF E0 ...
|---- 8 字节标记 -----|  |-- JPEG 文件 ...
```

前 8 字节按 UTF-16LE 解读为 `PNG` 和一个零字符，随后的 `FF D8 FF E0` 是这份 JPEG 文件的起始字节。**本次测试中的 PNG 和 JPEG 使用相同的标记。** 将带有该标记的 String 赋给 GROB 时，计算器会根据后面的文件内容解码。

由于标记中包含零值，打包程序在电脑端将标记和原始文件内容合并，再封装为 String，以避免 [PPL 使用加号拼接时可能发生的数据截断](../02-string-overwrite/)。在仓库根目录执行以下命令，第一条生成与 `pics.pak` 相同的资源包，第二条单独封装 JPEG。

```sh
python pack.py images 04-image-decode/grid.png 04-image-decode/grid.jpg -o example.pak
python pack.py image 04-image-decode/grid.jpg -o photo.s
```

单独使用 `photo.s` 时，可先执行 `s:=AFiles("photo.s");` 载入文件，显示前再执行 `G1:=s;` 解码。

## 文件读取与内存解码的耗时

两张测试图均来自同一幅 320×240 的图案，分别保存为 PNG 和基线 JPEG。左上角的白块和右下角的黑块用于初步检查解码结果。

| [grid.png](grid.png) · 2415 B | [grid.jpg](grid.jpg) · 11845 B |
| --- | --- |
| ![PNG 测试图](grid.png) | ![JPEG 测试图](grid.jpg) |

[PakBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip) 分别测试了直接读取图片文件、解码已载入的 String，以及从已载入的 List 取项后解码三种方式。[测试程序](../03-afiles-list/PakBench/PakBench.ppl) 将待测结果保存在 G8，将直接读取图片文件的结果保存在 G9。除尺寸和两个色块外，程序还比对了 17×13 个采样点。由于 JPEG 采用有损压缩，校验时以同一份 JPEG 的解码结果为基准。

| 320×240 测试图 | 直接读取图片文件 | 已读入的 String | 已读入的 List 取图 |
| --- | ---: | ---: | ---: |
| PNG | 78 ms | 84 ms | 84 ms |
| JPEG | 71.5 ms | 67.5 ms | 67.5 ms |

与直接读取图片文件相比，从内存解码 JPEG 的耗时减少了 4 ms，PNG 的耗时增加了 6 ms。两种格式下，从 List 取项后解码与直接解码内存中的 String 所得中位数均相同。对这组样本而言，List 的主要用途是集中存储图片并按编号访问。

计时截至 GROB 解码完成，后两列不含首次载入时间，三列均不含 `BLIT_P` 的绘制时间。估算动画帧率时还需计入资源包读取、绘制和切帧的开销。

[原始日志](../03-afiles-list/PAKLOG.s) · [测试结果](../RESULTS.md#pakbench) · [下一节 · 用 PNG 存储二进制数据](../05-png-data/)
