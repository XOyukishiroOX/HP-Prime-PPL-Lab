# SuperChinese 查词优化与实测

在 HP Prime G1 上输入 `zhongguo`，原引擎生成候选列表的单次耗时为 2793 ms。为定位这段时间内的文件读取开销，先根据[原版的 sc_words](LCD/SuperChineseEngine.hpprgm) 统计一次查询访问词库的次数。

**下载**　[SCBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCBench.hpappdir.zip) 用于对照测试两套引擎，[SCFast](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCFast.hpappdir.zip) 为优化后的输入法。两个应用均可独立安装，也可与原版共存。

## 一次查询中的 130 次文件读取

词库中每个音节编号占 9 位，双字词的两个编号共占 18 位，需要读取 3 字节。查询 `zhongguo` 时，原引擎先定位以 `zhong` 开头的双字词，再逐条读取记录，判断第二个音节是否为 `guo`。

这份词库中共有 126 条以 `zhong` 开头的双字词记录。按原引擎的调用位置和词条数计算，筛选过程需要调用 126 次 `AFilesB`。加上读取词索引、组索引、命中词的码点和首音节单字各一次，合计 130 次。统计范围仅限初始化完成后的单次查询。

## 词库分组与候选词写入

电脑端使用 [dictionary.py](dictionary.py) 重排词库。完整音节和有效前缀预先写入键表，单字候选按查询时所需的顺序排列，词条按前两个音节分组，最终生成三份常用表和 15 个词页。

输入法初始化时，通过 [AFiles](../) 读取 `keys.s`、`meta.s` 和 `han.s`。查询 `zhongguo` 时，先根据索引定位 `zhong` 对应的词页，再在页内查找 `guo` 对应的词组。最近使用的词页保留在内存中，仅在切换词页时重新读取文件。

[fast.ppl](fast.ppl) 中的 `fxFind` 继续核对长词的其余音节。同组双字词在文件中连续存放，确定起点和长度后，即可[整段写入候选缓冲区](../../02-string-overwrite/)。后续的单字候选也可一次写入。

## 不同输入下的查询耗时

[SCBench](bench.ppl) 先初始化两套引擎，核对候选内容、顺序及每个候选对应的拼音长度，再分别计时。为保证两组输出一致，优化版调用 `fxQuery` 生成完整的候选列表和拼音长度列表。计时不含键盘响应和界面绘制。

| 输入 | 原引擎 | 优化后 | 速度比 |
| --- | ---: | ---: | ---: |
| nihao | 570 ms | 15.857 ms | 35.95× |
| zhongguo | 2793 ms | 13 ms | 214.85× |
| z | 776 ms | 195 ms | 3.98× |

以 `zhongguo` 为例，原版每轮查询一次，三轮耗时分别为 2781、2797、2793 ms。优化版每轮查询 8 次，三轮总耗时分别为 104、103、104 ms，折算后单次耗时的中位数为 13 ms。**214.85 倍是整个查询流程的提速幅度**，其中包括索引、预排序、词页缓存和候选列表组装的共同影响。

输入单个字母 `z` 时，速度比降至 3.98 倍。这次查询包含 432 个单字候选，即使已经预排序，生成完整列表的查询仍需 195 ms。SCFast 的界面因此改用 `fxItem`，只读取当前页需要显示的候选，翻页时再读取下一页。

词库重排增加了存储开销。原始 `dict.bin` 为 221993 字节，转换后的 18 个 String 文件合计 834348 字节。单独测量重新初始化时，`Load` 耗时由 439 ms 降至 13.25 ms。[其他查询与读写结果](../../RESULTS.md#scbench)

## 安装与测试

解压 ZIP 后，用 HP Connectivity Kit 将整个 `.hpappdir` 文件夹传入计算器。若首次启动时显示空白页，在应用内按 Shift + 1 进入 Main，选择“检查”，退出后重新打开应用。

- **SCBench** 按 Enter 开始测试。结果页使用左右键翻页，按 Enter 切换单位，按 Esc 退出。下一次测试会覆盖原记录，如需保留日志，请先切换至其他应用，再将目录中的 `SCLOG.s` 导回电脑。
- **SCFast** 点击候选词即可输入，点击双箭头展开候选列表。清空拼音后，点击右侧按钮退出。从应用图标启动时，输入结果保存在 `SCText` 中。

[SCLOG.s](../SCLOG.s) 来自 HP Prime G1 真机，固件为 `20260909-backdoorfix`，20 项测试全部通过。日志中的 `PRC-7` 代表 `zhong hua ren min gong he guo`。两套查询引擎的对照测试在真机上完成，SCFast 键盘交互仅在运行 `20250915` 的 G1 模拟器上验证。

## 日志复算

在仓库根目录使用 Python 3.12 执行 `python results.py 01-afiles-string/SCLOG.s` 即可复算。每项先校验结果，预热后计时三轮。以 `ToStr16K` 为例，`AFiles` 每轮读取 20 次，三轮总耗时分别为 107、106、107 ms，单次耗时的中位数为 107 ÷ 20 = 5.35 ms。

速度比按未舍入的耗时计算。计时包含循环和函数调用，不含校验、界面绘制和日志写入。1 KiB 按 1024 字节计算，1 MB/s 按每秒 1000000 字节计算。

## 来源与构建

原版 [SuperChinese](https://github.com/lcd-xvii/super-chinese) 由 LCD 开发。本次以 [2026 年 9 月 27 日的纯 PPL 版](https://www.cncalc.org/thread-26065-1-1.html) 为基础，原版文件保存在 `LCD/`，按 [GNU GPL v3](COPYING) 分发。原始 SuperChinese.zip 的 SHA-256 为 `93ccc8624e9b030437f9092dd074877a44a3d671821aaee6e2550317706253c4`。词库转换、引擎、界面改动和测试程序对应 2026 年 12 月 31 日的版本。

| 源码 | 作用 |
| --- | --- |
| [dictionary.py](dictionary.py) | 解包原始词库，生成键表、元数据、单字池和 15 个词页 |
| [fast.ppl](fast.ppl) | 解析拼音，缓存一页词，按候选范围组装结果 |
| [bench.ppl](bench.ppl) | 预热、计时、候选逐项验证、显示结果和保存日志 |
| [build.py](build.py) | 拼装完整 Main，生成 SCBench 和 SCFast 两个应用 |
| [verify.py](verify.py) | 从原始字典独立重建分组，核对词条顺序、包内容和最终源码 |

在本目录运行 `python build.py` 生成应用，再运行 `python verify.py` 核对词库。两步均只依赖 Python 标准库。应用、完整 PPL 源码和 ZIP 输出到 `dist/`，不会覆盖本目录中的下载包。构建脚本仅在 `evidence/` 中的编译记录与生成的 Main 源码一致时复用该记录。修改程序后，请在计算器编辑器中重新检查。

SCBench、SCFast 和对应的独立示例都通过了 `20250915` 与 `20260909-backdoorfix` 的离线 PPL 编辑器检查。
