# PakBench 1.0

[PakBench.ppl](PakBench.ppl) 是完整的纯 PPL 测速程序。[build.py](build.py) 根据固定的字节序列、测试图和伪随机种子生成样本，校验对象头、顺序、图片和 PNG 数据页，最后生成一个应用目录和 ZIP。

## 复现构建

在本目录运行下列命令。

```sh
python -m pip install Pillow==10.4.0
python build.py --compiled
```

`templates/` 是空白应用和 Main 容器。`--compiled` 仅在 `evidence/PakBench.hpappprgm` 内含的源码与当前文件一致时生效。修改源码后可运行 `python build.py` 制作源码包，再在计算器上检查 Main。构建产物在 `dist/` 下。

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

每项先校验，失败则跳过计时。`DIFF` 表示内容或长度不符，`ERR` 记录出错环节。每项结束后保存并读回核对 `PAKLOG.s`。末行中 `RUN` 为运行中，`STOP` 为手动提前结束，`DONE` 为全部执行完毕。日志每行依次是名称、状态、字节数、每轮次数、三轮总毫秒、备注。图片项目字节数填零，按每秒解码次数报告。

[真机日志](../PAKLOG.s) 与 [复算结果](../../RESULTS.md#pakbench) 中保留了 PlusNUL 的 `len 0/4096`，可与 [二进制拼接示例](../../02-string-overwrite/) 对照。
