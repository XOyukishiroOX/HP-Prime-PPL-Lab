# SuperChinese 查词，时间花在哪里？

在 G1 上输入 `zhongguo`，原引擎光把候选词列出来就要 2793 ms。先看一遍 [原版的 sc_words](LCD/SuperChineseEngine.hpprgm)，就能明白为什么区区两个音节会读这么多次文件。

**下载**　[SCBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCBench.hpappdir.zip) 跑两套引擎的对照测试，[SCFast](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCFast.hpappdir.zip) 直接试优化后的输入法。两个应用都能单独装，也能和原版共存。

## 查一个词，要读 130 次文件

词库里每个音节编号占 9 位，双字词两个编号共 18 位，读一条记录要 3 字节。查 `zhongguo` 时，原引擎先找到以 `zhong` 开头的双字词，再逐条读出来判断第二个音节是不是 `guo`。

这份词库里恰好有 126 条这样的记录。按原引擎的调用位置和词条数统计，光筛选就有 126 次 `AFilesB`，再加上词索引、组索引、命中词的码点和首音节单字各一次，一共 130 次。这里数的是初始化完成后一次查询会走到的调用，不含启动时读表。

## 把同一组候选放到一起

先在电脑上用 [dictionary.py](dictionary.py) 整理词库，把完整音节和有效前缀预先编进键表。单字候选提前排好，词条按前两个音节分组，生成三份常用表和 15 个词页。

输入法初始化时用 [AFiles](../) 读进 `keys.s`、`meta.s` 和 `han.s`。再查 `zhongguo`，就可以从索引找到 `zhong` 所在的那一页，在页内定位 `guo` 对应的一组词。最近使用的词页留在内存里，换页才重新读文件。

[fast.ppl](fast.ppl) 里的 `fxFind` 会继续核对长词用到的音节。同一组双字词在文件里已经挨在一起，找到起点和长度，就能[整段写进候选缓冲区](../../02-string-overwrite/)。后面的单字候选也能一次写完。

## 换几个输入再测

[SCBench](bench.ppl) 让两套引擎都完成初始化，核对候选的内容、顺序和每个候选用掉的拼音长度，再分别计时。为了让两边做完同样的事，优化版用 `fxQuery` 生成完整的两个列表。键盘响应和绘图都不在这个时间里。

| 输入 | 原引擎 | 优化后 | 速度比 |
| --- | ---: | ---: | ---: |
| nihao | 570 ms | 15.857 ms | 35.95× |
| zhongguo | 2793 ms | 13 ms | 214.85× |
| z | 776 ms | 195 ms | 3.98× |

`zhongguo` 那行原版三轮分别跑了 2781、2797、2793 ms，每轮一次。优化版每轮跑 8 次，三轮总时长分别是 104、103、104 ms，折算下来单次中位数是 13 ms。**214.85 倍是整个查询过程的变化**，包括索引、预排序、词页缓存和组装候选。

再试一个字母 `z`，就只快了 3.98 倍。这次有 432 个单字候选，即使顺序已经排好，把它们全放进结果列表还是花了 195 ms。所以实际的 SCFast 界面让 `fxItem` 只取当前显示的那几项，翻页时再取下一批。

这样做也多占了空间。原来的 `dict.bin` 是 221993 字节，转换后的 18 个 String 文件合计 834348 字节。单独测重新初始化，`Load` 一项从 439 ms 降到了 13.25 ms。[其余查询和读写成绩](../../RESULTS.md#scbench)

## 自己跑一次

解压 ZIP，用 HP Connectivity Kit 传入整个 `.hpappdir` 文件夹。若打开只看到白页，在应用里按 Shift + 1 进入 Main，点“检查”，退出后重新打开。

- **SCBench** 按 Enter 开始，左右翻页，Enter 换单位，Esc 退出。切换到其他应用后再导回目录中的 `SCLOG.s`，下一次测试会覆盖上次的记录。
- **SCFast** 点候选上屏，双箭头展开候选，清空拼音后点右侧按钮退出。从应用图标打开时，输入结果会留在 `SCText` 里。

[SCLOG.s](../SCLOG.s) 来自 HP Prime G1 真机，固件 `20260909-backdoorfix`，共 20 项全部通过。`PRC-7` 是 `zhong hua ren min gong he guo`。真机比较了两个查询引擎，SCFast 键盘交互只在 20250915 的 G1 模拟器上试过。

在仓库根目录用 Python 3.12 执行 `python results.py 01-afiles-string/SCLOG.s` 即可复算。每项先核对结果、预热，再跑三轮。以 `ToStr16K` 为例，AFiles 每轮读 20 次，三轮各用 107、106、107 ms，单次中位数为 107 ÷ 20 = 5.35 ms。倍数按未舍入的耗时计算，计时包含循环和函数调用，不含校验、画界面和写日志。1 KiB 按 1024 字节算，1 MB/s 按每秒 1000000 字节算。

## 来源与构建

原版是 LCD 的 [SuperChinese](https://github.com/lcd-xvii/super-chinese)。这里使用 [2026 年 9 月 27 日的纯 PPL 版](https://www.cncalc.org/thread-26065-1-1.html)，保留在 `LCD/`，按 [GNU GPL v3](COPYING) 分发。原始 SuperChinese.zip 的 SHA-256 为 `93ccc8624e9b030437f9092dd074877a44a3d671821aaee6e2550317706253c4`。词库转换、引擎、界面改动和测试程序对应 2026 年 12 月 31 日这版。

| 源码 | 作用 |
| --- | --- |
| [dictionary.py](dictionary.py) | 解包原始词库，生成键表、元数据、单字池和 15 个词页 |
| [fast.ppl](fast.ppl) | 解析拼音，缓存一页词，按候选范围组装结果 |
| [bench.ppl](bench.ppl) | 预热、计时、候选逐项验证、显示结果和保存日志 |
| [build.py](build.py) | 拼装完整 Main，生成 SCBench 和 SCFast 两个应用 |
| [verify.py](verify.py) | 从原始字典独立重建分组，核对词条顺序、包内容和最终源码 |

在本目录运行 `python build.py`，然后用 `python verify.py` 核对词库，两步都只用 Python 标准库。应用、完整 PPL 和 ZIP 会生成在 `dist/`，不会覆盖本目录的下载包。只有 `evidence/` 中的编译记录与生成的 Main 源码一致时才会复用。改过程序后请在计算器编辑器里重新检查。

SCBench、SCFast 和对应的独立示例都通过了 `20250915` 与 `20260909-backdoorfix` 的离线 PPL 编辑器检查。
