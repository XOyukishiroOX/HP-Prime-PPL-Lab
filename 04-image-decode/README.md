# 04 · 从内存解码 PNG 和 JPEG

[上一节](../03-afiles-list/) 把图片文件装进了 List。取出其中一项，手里已经有了整张图的文件内容，能不能直接交给 GROB 解码，省去写临时文件再读回来的过程？

先拿现成的 [pics.pak](pics.pak) 试一下，计算器上只要传这一个数据文件。它的第一项是 PNG，第二项是 JPEG，下面几行把它们分别解到 G1 和 G2，最后画的是第一张。

```pascal
LOCAL pics;
pics:=AFiles("pics.pak");
G1:=pics(1);
G2:=pics(2);
BLIT_P(G0,0,0,G1);
```

也可以把 [demo.ppl](demo.ppl) 贴进空白应用的 Main，检查后运行 `ShowPicture(1)` 看 PNG，`ShowPicture(2)` 看 JPEG。按 Esc 后会返回图像尺寸，并恢复 G8 里原来的图。

## 为什么 JPEG 前面也有 PNG？

对比一下 [grid.jpg](grid.jpg) 和打包后的 String。跳过 String 自己的 8 字节对象头，数据区是这样开头的。

```text
50 00 4E 00 47 00 00 00  FF D8 FF E0 ...
|---- 8 字节标记 -----|  |-- JPEG 文件 ...
```

前 8 个字节按 UTF-16LE 读就是 `PNG` 加一个零，之后的 `FF D8 FF E0` 才是这张 JPEG 文件的开头。试过的 PNG 和 JPEG **都用同一个标记**。把带标记的 String 赋给 GROB，就可以让计算器解图。

标记里有零，直接在电脑端把字节拼好再封装成 String，能避开 [PPL 加号拼接丢数据的问题](../02-string-overwrite/)。在仓库根目录运行下面的命令，第一条生成和 `pics.pak` 相同的包，第二条只包一张 JPEG。

```sh
python pack.py images 04-image-decode/grid.png 04-image-decode/grid.jpg -o example.pak
python pack.py image 04-image-decode/grid.jpg -o photo.s
```

如果只用第二条的 `photo.s`，可以先用 `s:=AFiles("photo.s");` 读进来，等要显示的时候再执行 `G1:=s;`。

## 提前读进内存会更快吗？

同一幅 320×240 的图案，分别存成 PNG 和基线 JPEG。左上角的白块、右下角的黑块用来确认解出来的图对不对。

| [grid.png](grid.png) · 2415 B | [grid.jpg](grid.jpg) · 11845 B |
| --- | --- |
| ![PNG 测试图](grid.png) | ![JPEG 测试图](grid.jpg) |

[PakBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip) 分别测了直接读图片文件、解码预先读好的 String、从已载入的 List 取一项再解码。[测试程序](../03-afiles-list/PakBench/PakBench.ppl) 把结果放在 G8，G9 里留一份直接读文件的结果。除了尺寸和两个色块，还比对了 17×13 个采样点。JPEG 有损，比较时两边用的是同一份 JPEG。

| 320×240 测试图 | 直接读取图片文件 | 已读入的 String | 已读入的 List 取图 |
| --- | ---: | ---: | ---: |
| PNG | 78 ms | 84 ms | 84 ms |
| JPEG | 71.5 ms | 67.5 ms | 67.5 ms |

JPEG 从内存解码比直接读文件少花 4 ms，PNG 反而多用 6 ms。两种格式下，从列表取图和直接用内存里的 String 测出来的中位数都一样。这张图上，打包最实用的地方是能按编号取图，少管一堆小文件。

这些时间只算到解出 GROB。后两项不含首次载入，也都没有算 `BLIT_P`。拿来连续放动画的话，还得给读包、绘制和切帧留时间。

[原始日志](../03-afiles-list/PAKLOG.s) · [测试结果](../RESULTS.md#pakbench) · [下一步，拿 PNG 存数据](../05-png-data/)
