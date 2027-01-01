# PakBench 1.0

**[下载 PakBench.hpappdir.zip](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip)**，解压后用连接工具传入整个 `PakBench.hpappdir` 文件夹，打开按 Enter 就能跑。跑完用左右键翻页，Enter 换单位，Esc 退出。

如果第二页有一行 `PlusNUL` 显示 `DIFF`，先看看后面是不是 `len 0/4096`。我这台 G1 也碰到了，两段开头都是零的数据用加号拼起来，结果一个单元都没留下。[这个实验的几种写法](../../02-string-overwrite/)

想看具体怎么测的，翻 [PakBench.ppl](PakBench.ppl) 就行。测试图、随机数和各种文件头都由 [build.py](build.py) 生成，伪随机种子固定，方便换台机器用同一组数据再跑一遍。

## 想自己改程序的话

在本目录跑下面两行，生成的应用和 ZIP 都在 `dist/`，不会覆盖旁边放好的下载包。

```sh
python -m pip install Pillow==10.4.0
python build.py --compiled
```

`templates/` 里是空白应用和 Main 模板。加上 `--compiled` 会先核对 `evidence/PakBench.hpappprgm` 里的源码。改过程序的话，直接跑 `python build.py`，传到计算器上再检查 Main 就行。

## 日志对照

| 项目 | 测量内容 |
| --- | --- |
| S02、S12、L06 / L16 × S02 / S12 | 16 KiB 单个 String 或四项列表，比较类型、长度、次序及全部单元 |
| PlusText、WriteText | 两段各 4 KiB 普通文本，一次加号或预分配后两次覆写 |
| PlusNUL、WriteNUL、BitJoin | 改用各自以零开头的两段数据，BitJoin 使用 REPLACE、BITXOR、ROTATE 和 BITOR |
| Cross | 从字节偏移 14336 开始取 4096 字节，读两个文件再覆写 |
| BytesLoop、FileSlice | 从字节偏移 4096 开始取 4096 字节，逐字节合并和读页后切片 |
| Slice、MID、ListItem | 同样的 4 KiB 输出，事先把页或列表读进内存 |
| OddSlice | 已缓存的错位页，从原始偏移 4097 取 4096 字节 |
| PNG / JPG 的 file、mem、list | 原图片文件、已读入的 String、已读入的 List，计到解出 GROB |
| Lo / Hi 的 raw、fileG、memG | 读原始 String、读 PNG 封装文件到 GROB、从内存 PNG 到 GROB |
| take、memS、fileS | 预解码图转回 String、从内存 PNG 到 String、从封装文件到 String |

每项先核对结果，对不上就跳过计时，接着跑下一项。`DIFF` 表示内容或长度有差异，`ERR` 后面会写出错的步骤。每测完一项都会把 `PAKLOG.s` 存一次再读回来核对。中途想停可以按 Esc，等当前项目结束就好。

日志末行的 `RUN` 表示当时还在跑，`STOP` 是中途退出，`DONE` 是全部跑完。每行依次记了名称、状态、字节数、每轮次数、三轮各自的总毫秒和备注。图片那几项的字节数填零，用每秒解码次数表示速度。

[真机日志](../PAKLOG.s) · [复算结果](../../RESULTS.md#pakbench)
