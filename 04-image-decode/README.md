# 04 · 从内存中的 String 解码 PNG 和 JPEG

将 [pics.pak](pics.pak) 放进空白应用目录，复制 [demo.ppl](demo.ppl) 到 Main 并检查。`ShowPicture(1)` 显示 PNG，`ShowPicture(2)` 显示 JPEG，按 Esc 返回图像尺寸。示例使用 G8，正常退出时恢复原来的图。

两张图由同一个 320×240 测试图案编码而来，左上白块和右下黑块用来检查解码结果。

| [grid.png](grid.png) · 2415 B | [grid.jpg](grid.jpg) · 11845 B |
| --- | --- |
| ![PNG 测试图](grid.png) | ![JPEG 测试图](grid.jpg) |

## 打包

```sh
python pack.py images 04-image-decode/grid.png 04-image-decode/grid.jpg -o example.pak
python pack.py image 04-image-decode/grid.jpg -o photo.s
```

第一条命令生成与 `pics.pak` 相同的包。第二条生成单个图片 String，适合用 `s:=AFiles("photo.s");` 预载后再执行 `G1:=s;`。两种格式的前缀都用 UTF-16LE 编码的 `PNG\0`，后面紧跟原始图片文件。以 JPEG 为例，从 String 的数据区开头看是这样：

```text
50 00 4E 00 47 00 00 00  FF D8 FF E0 ...
|---- 8 字节标记 -----|  |-- JPEG 文件 ...
```

标记中有零值，直接在电脑上拼好原始字节最方便。不要依赖 PPL 字符串加号来拼二进制数据，见 [02](../02-string-overwrite/)。

## 实测范围

[PakBench](../03-afiles-list/PakBench/PakBench.ppl) 用 `G8` 解出测试图，`G9` 保留同一文件的直接读取结果。检查宽高、两个黑白标记和 17×13 个采样点。JPEG 的参照是同一份 JPEG 的文件解码结果，允许它和无损原图有差别。

| 路径 | PNG | 基线 JPEG |
| --- | ---: | ---: |
| 图片文件读入并解码 | 78 ms | 71.5 ms |
| 已在内存的 String | 84 ms | 67.5 ms |
| 已载入 List 取项再解码 | 84 ms | 67.5 ms |

测试不计显示，只覆盖这一组图及编码参数。实际连续播放还要考虑读包、绘制和调度时间。
