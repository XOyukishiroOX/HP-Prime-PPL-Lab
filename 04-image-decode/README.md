# 04 · 从内存中的 String 解码 PNG 和 JPEG

先试试只传一个 [pics.pak](pics.pak)，下面两个图片文件都不用传。把 [demo.ppl](demo.ppl) 贴进空白应用的 Main，检查后运行 `ShowPicture(1)` 看 PNG，`ShowPicture(2)` 看 JPEG。按 Esc 退出会返回图片尺寸，顺便把 G8 里原来的图放回去。

两张图都是用同一幅 320×240 的图案生成的。我在左上角留了块白色，右下角留了块黑色，方便检查解出来的图。

| [grid.png](grid.png) · 2415 B | [grid.jpg](grid.jpg) · 11845 B |
| --- | --- |
| ![PNG 测试图](grid.png) | ![JPEG 测试图](grid.jpg) |

## 打包

```sh
python pack.py images 04-image-decode/grid.png 04-image-decode/grid.jpg -o example.pak
python pack.py image 04-image-decode/grid.jpg -o photo.s
```

第一条命令会打出和 `pics.pak` 一样的包。只想试一张 JPEG 的话，用第二条就行，先用 `s:=AFiles("photo.s");` 把图读进来，等要用的时候再写一句 `G1:=s;`。

```text
50 00 4E 00 47 00 00 00  FF D8 FF E0 ...
|---- 8 字节标记 -----|  |-- JPEG 文件 ...
```

把 `photo.s` 的 String 头跳过去，就能看到上面这串字节。前面写着 PNG，后面却是货真价实的 JPEG 文件。这个标记里有零，我直接在电脑端拼好了，省得碰上 [加号丢数据的问题](../02-string-overwrite/)。

## 实测范围

跑 [PakBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip) 时，[测试程序](../03-afiles-list/PakBench/PakBench.ppl) 把要检查的图解到 G8，G9 里留一份从同一个文件直接读出来的图。除了宽高和两个黑白块，还对了 17×13 个采样点。JPEG 压缩本来就会有损失，所以这里拿同一个 JPEG 的两种读法互相比。

| 路径 | PNG | 基线 JPEG |
| --- | ---: | ---: |
| 图片文件读入并解码 | 78 ms | 71.5 ms |
| 已在内存的 String | 84 ms | 67.5 ms |
| 已载入 List 取项再解码 | 84 ms | 67.5 ms |

这里只测了这一组图，时间算到解出 GROB 为止。要拿来连续放动画，还得给读包、绘制和切帧留时间。
