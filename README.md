# HP Prime PPL Lab

五个纯 PPL 实验，研究怎样在 HP Prime 上读字库、拼接二进制数据、给图片打包，以及借用 PNG 解码器存放 16 位数据。仓库里有可直接试的样本、电脑端打包工具、两个测速程序和 G1 真机的原始日志。

**[下载测速程序](https://github.com/XOyukishiroOX/HP-Prime-PPL-Lab/releases/tag/v1.0.0) · [查看全部 56 项结果](RESULTS.md) · [SCBench 原始日志](01-afiles-string/SCLOG.s) · [PakBench 原始日志](03-afiles-list/PAKLOG.s)**

| 遇到的问题 | 先看这个实验 | 在 G1 上测到的结果 |
| --- | --- | --- |
| 读完文件还要逐字节转成字符串 | [01 · AFiles 直接读 String](01-afiles-string/) | 生成相同的 16 KiB String，2593 → 5.35 ms |
| 循环拼接越来越慢，或二进制片段丢失 | [02 · String 原地块覆写](02-string-overwrite/) | 分 32 块复制 16 KiB，15.43 → 5.88 ms |
| 一堆小文件，想合并后按编号取 | [03 · AFiles 直接读 List](03-afiles-list/) | 四种文件头组合都能读，16 KiB 约 5.3 ms |
| 图已在内存里，想直接显示 | [04 · PNG 和 JPEG 内存解码](04-image-decode/) | 从已读入的列表解出一张 320×240 PNG 用 84 ms，JPEG 用 67.5 ms |
| 能否借 PNG 存数据，省点空间 | [05 · 把 16 位数据装进 PNG](05-png-data/) | 一组 8 KiB 规律数据压到 276 B，完整读回 String 需要 215 ms |

## 先跑一次

在 [Releases](https://github.com/XOyukishiroOX/HP-Prime-PPL-Lab/releases/tag/v1.0.0) 下载需要的 ZIP。解压后用 HP Connectivity Kit 把整个 `.hpappdir` 目录传进计算器，应用目录里的数据文件要一起传。计算器端只用 PPL，电脑端的 Python 脚本用于准备样本和复算结果。

| 下载 | 能试什么 | 结果 |
| --- | --- | --- |
| [SCBench](https://github.com/XOyukishiroOX/HP-Prime-PPL-Lab/releases/download/v1.0.0/SCBench.hpappdir.zip) | 读文件、分块复制、输入法查词，共 20 项 | `SCLOG.s` |
| [PakBench](https://github.com/XOyukishiroOX/HP-Prime-PPL-Lab/releases/download/v1.0.0/PakBench.hpappdir.zip) | 文件头、拼接、分页、图片和二进制解压，共 36 项 | `PAKLOG.s` |
| [SCFast](https://github.com/XOyukishiroOX/HP-Prime-PPL-Lab/releases/download/v1.0.0/SCFast.hpappdir.zip) | 体验改过查询引擎的 SuperChinese | 输入法应用，独立安装 |

打开测速应用，按 **Enter** 开始，完成后左右翻页，Enter 切换单位，Esc 退出。切到别的应用后再把原应用目录导回电脑。再次运行会覆盖上一次的同名日志。若打开只看到空白页，在该应用内按 Shift + 1，进入 Main，按“检查”，退出并重新打开应用。

只看某个写法也可以。每个目录的 `demo.ppl` 都是独立示例，把代码放到一个空白应用的 Main，连同该节指定的数据文件一起导入，检查源码后在当前应用调用相应的导出函数。各节列出了预期结果。

## 1. 为什么同样读文件，有时能快几百倍

假设目标是从文件里取出 8192 个 16 位整数。`AFilesB` 很适合按字节偏移读取，但返回的是字节列表。想得到 String，还要把两个相邻字节合成一个数，执行 8192 次，再写回目标串。

另一种做法是在电脑上写好 Prime 能识别的 String 文件，计算器只需要 `s:=AFiles("demo.s");`。读出以后，`s[1]` 取第一个 16 位数，`s(1,4)` 取前四个单元组成的 String。文件中可以有零值。

| SCBench 项目 | AFilesB 路径 | AFiles 路径 | A/B |
| --- | ---: | ---: | ---: |
| 只读 16 KiB | 94.50 ms | 5.263 ms | 17.95× |
| 只读 32 KiB | 191 ms | 9.364 ms | 20.40× |
| 只读 64 KiB | 411 ms | 17.667 ms | 23.26× |
| 读 16 KiB，最后得到相同的 String | 2593 ms | 5.350 ms | 484.67× |

前三项的 A 路径每次读 4096 字节，下一块覆盖上一个列表，B 路径整读一个 String。最后一项才要求两边交出相同的结果。**484.67 倍包含省下的逐字节合并循环**，只看 64 KiB 读入时测到的是 23.26 倍。

### 只取中间一段

`AFiles` 每次还原整个对象。把大文件预先切成 16 KiB 的页，保留最近用到的一页，就能在页内反复切片。以从零计的字节偏移 4096 开始，取 4096 字节，换算成 PPL 就是 `page(2049,2048)`。

| 同样取出 4 KiB String | 单次耗时 |
| --- | ---: |
| AFilesB 读 4 KiB，循环合并字节 | 651 ms |
| AFiles 读 16 KiB，再切片 | 6.125 ms |
| 已在内存中，直接切片 | 0.510 ms |
| 已在内存中，MID | 0.545 ms |
| 已在内存中，从 List 取第 2 项 | 0.517 ms |

前两行相差 106.29 倍。后面三行都省掉了读文件这一步，如果同一页只用一次，应该看第二行。奇数偏移和跨页处理见 [01 的例子](01-afiles-string/#页内偏移)。

## 2. 一次拼接和循环拼接要分开看

`dst(4):=src(2,5);` 会从 `src` 的第 2 个单元取 5 个，写到 `dst` 的第 4 个位置。目标串原来是 `abcdefghij`，源串为 `0123456789`，处理后就成了 `abc12345ij`。

这里说的“原地”指从指定位置覆盖已有内容。保留旧串的引用会影响耗时，不能据此断定底层始终复用同一块内存。

| 每次复制多少个 16 位单元 | 总循环次数 | 用加号拼接 | 预分配后覆写 | A/B |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 2048 | 895 ms | 262 ms | 3.42× |
| 16 | 512 | 224 ms | 67.5 ms | 3.32× |
| 64 | 128 | 57.5 ms | 18 ms | 3.19× |
| 256 | 32 | 15.429 ms | 5.882 ms | 2.62× |

这组固定复制 16 KiB，覆写计时包含准备缓冲区。换成只拼两段普通文本，总共 8 KiB，加号用 0.495 ms，覆写用 1.021 ms。只拼两段时直接用加号反而快。

二进制数据还有个更重要的问题。两段都以零开头，各 2048 个单元，用 `+` 拼完的长度为 **0**。这就是 PakBench 唯一的 `DIFF`。块覆写和位运算拼接都保留了全部 4096 个单元，分别耗时 1.076 和 2.590 ms。[完整测试和复现方法](02-string-overwrite/)

## 3. 把多段数据打成一个 List

List 文件由 8 字节头和若干个完整的 String 对象组成。**磁盘上按逆序写入**，还原后才能按原顺序访问。读包一次就能用 `bag(2)` 取第二项，无需自己维护每一段的偏移表。

每个包有四项，每项 4 KiB。两种外层头、两种内层头交叉组合，检查了列表类型、项数、顺序和所有 8192 个单元。

| 外层文件头 | String 用 FF FF 02 00 | String 用 FF FF 12 00 |
| --- | ---: | ---: |
| FF FF 06 00 | 5.300 ms | 5.350 ms |
| FE FF 16 00 | 5.316 ms | 5.300 ms |

列表取项很方便，但读入时整个包都占内存。图片很多时，按场景或章节分包通常更合适。这几种头是实测能读的组合，其他标志位的含义没有逐一确认。[四个样本和字节布局](03-afiles-list/)

## 4. 内存中的图片怎么交给 GROB

在 PNG 或 JPEG 的原始文件字节前加上 `50 00 4E 00 47 00 00 00`，再把整体封装成 String。两种图片都用这个标记。下面的 `pics.pak` 已经打包好，第一项是 PNG，第二项是 JPEG。

```pascal
LOCAL pics;
pics:=AFiles("pics.pak");
G1:=pics(1);
G2:=pics(2);
BLIT_P(G0,0,0,G1);
```

| 320×240 测试图 | 直接读取图片文件 | 已读入的 String | 已读入的 List 取图 |
| --- | ---: | ---: | ---: |
| PNG | 78 ms | 84 ms | 84 ms |
| JPEG | 71.5 ms | 67.5 ms | 67.5 ms |

三种路径都计到解出图片为止，屏幕绘制不在计时内。内存两列不含首次载入。JPEG 在这张图上省了 4 ms，PNG 多花了 6 ms。打包的好处主要是按编号取图和减少散文件，不能保证每张图都解得更快。[原图和打包命令](04-image-decode/)

## 5. 让 PNG 帮忙压缩一页数据

每个像素装一个 16 位数。R 固定为 0，G 存高八位，B 存低八位。比如“中”的编码 `0x4E2D` 对应像素 `#004E2D`。单行 4096 像素就能放 8192 字节，解到 GROB 后用 `GETPIX_P` 直接取数。

| 各 8 KiB 原文 | 重复规律数据 | 伪随机数据 |
| --- | ---: | ---: |
| 原始 String 文件大小 | 8202 B | 8202 B |
| PNG 封装后大小 | 276 B | 9760 B |
| 直接读原始 String | 4.2 ms | 10.4 ms |
| 读 PNG 封装文件到 GROB | 5.632 ms | 63 ms |
| 内存 PNG 到 GROB | 4.565 ms | 40 ms |
| 从 GROB 取回整个 String | 175 ms | 174 ms |
| 内存 PNG 到 String | 205 ms | 218 ms |
| 读 PNG 封装文件到 String | 215 ms | 228 ms |

**只查几个值时，可以把数据留在 GROB 里。** 规律样本从内存解到 GROB 用 4.565 ms，逐个取回 4096 个像素再组装成 String 却要 175 ms。如果每次都要完整的 String，直接存原始 String 更快。两组原始文件等长但读入耗时不同，单凭这份日志无法解释差异。

各行独立计时，最后两行测的是完整路径。两组数据专门用来对比可压缩性，实际字库或地图要用自己的内容再测。[转换脚本、示例和逐单元校验](05-png-data/)

## 实际例子 · SuperChinese 查词

在 [LCD 的 SuperChinese](https://github.com/lcd-xvii/super-chinese) 上试了前两种写法。原引擎预热后查询 `zhongguo` 会调用 130 次 `AFilesB`，其中 126 次各读 3 字节。优化版先在电脑上建好索引和排序，把同一组的候选放在一起。计算器缓存最近用过的词页，查到范围后按段覆写候选缓冲区。

| 输入 | 原引擎 | 优化后 | 速度比 |
| --- | ---: | ---: | ---: |
| nihao | 570 ms | 15.857 ms | 35.95× |
| zhongguo | 2793 ms | 13 ms | 214.85× |
| z | 776 ms | 195 ms | 3.98× |

代价是词库从 221993 B 增至 834348 B。`z` 会产生 432 个单字候选，光把完整结果列出来仍要花时间。表里的速度比包含预建索引、排序、缓存和构造候选的收益，计时不含键盘和绘图。测试核对了候选和消耗的拼音长度。[查询实现](01-afiles-string/SCBench/fast.ppl) · [电脑端转换](01-afiles-string/SCBench/dictionary.py)

## 数据来源和复现

- 真机数据来自同一台 HP Prime G1，固件 `20260909-backdoorfix`。机型和固件由测试者提供，日志本身不记录这些信息。SCBench 20 项全部通过，PakBench 36 项跑完，其中 35 项通过，1 项记录到可复现的内容差异。
- 先核对输出，再预热和标定每轮次数。用三轮批次总毫秒的中位数除以每轮次数。计时含调用和循环，排除结果校验、画界面、写日志。吞吐量按原始数据量算，1 KiB = 1024 B，1 MB/s = 1000000 B/s。
- 举例说，`ToStr16K` 的 B 路径每轮执行 20 次，三轮共用 107、106、107 ms，单次中位数为 107 ÷ 20 = 5.35 ms。所有倍数按未舍入数值相除。
- 三个应用包及五份独立示例通过 `20250915` 和 `20260909-backdoorfix` 的离线 PPL 编辑器检查。独立示例供学习，真机计时来自两个测速应用。SCFast 键盘交互只在 20250915 的 G1 模拟器上验证过。

在仓库根目录用 Python 3.12 运行。日志复算和常规封包只需标准库，构建 PakBench 或将二进制数据转成 PNG 需要 Pillow。

```sh
python results.py
python results.py SCLOG.s PAKLOG.s -o my-results.md
python pack.py --help
python 01-afiles-string/SCBench/build.py
python 01-afiles-string/SCBench/verify.py
python -m pip install Pillow==10.4.0
python 03-afiles-list/PakBench/build.py --compiled
```

省略日志路径时使用仓库中的两份记录。各构建脚本将结果写入自身目录的 `dist/`，复用编辑器编译记录时会核对源码。修改 PakBench 后请去掉 `--compiled` 生成源码包，在计算器上检查 Main。各节的打包命令均从仓库根目录运行。

[SCBench 和 SCFast 的来源与构建说明](01-afiles-string/SCBench/) · [GPL v3 原文](01-afiles-string/SCBench/COPYING) · [PakBench 的测试定义](03-afiles-list/PakBench/)
