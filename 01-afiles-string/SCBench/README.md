# SCBench 和 SCFast

[原作 SuperChinese](https://github.com/lcd-xvii/super-chinese) 作者为 LCD。本目录基于 [2026 年 9 月 27 日的纯 PPL 版本](https://www.cncalc.org/thread-26065-1-1.html)，按 [GNU GPL v3](COPYING) 分发。原始输入来自 SuperChinese.zip，SHA-256 为 `93ccc8624e9b030437f9092dd074877a44a3d671821aaee6e2550317706253c4`。`LCD/` 保留构建用的原版文件。

2026 年 12 月 31 日的改动包括预计算词库索引、按页加载、候选块覆写、输入法界面按需取词，以及加入对照测速。仓库版构建脚本直接读取 `LCD/`，无需另行下载词库。

| 源码 | 作用 |
| --- | --- |
| [dictionary.py](dictionary.py) | 解包原始词库，生成键表、元数据、单字池和 15 个词页 |
| [fast.ppl](fast.ppl) | 解析拼音，缓存一页词，按候选范围组装结果 |
| [bench.ppl](bench.ppl) | 预热、计时、候选逐项验证、显示结果和保存日志 |
| [build.py](build.py) | 拼装完整 Main，生成 SCBench 和 SCFast 两个应用 |
| [verify.py](verify.py) | 从原始字典独立重建分组，核对词条顺序、包内容和最终源码 |

在本目录执行 `python build.py` 和 `python verify.py`，仅使用 Python 标准库。`dist/` 下有两份最终 PPL、可导入的应用目录和 ZIP。`evidence/` 保留计算器编辑器生成的程序记录，只有内含源码与新拼装的 Main 相同时才会复用。源码有变动时需在计算器编辑器中重新检查。

SCBench 的 `Read` 和 `ToStr` 使用同一个确定性字节序列。`Load` 对比重新初始化。查词时两个引擎都先完成初始化，计时前核对候选、消耗长度和按需索引。`PRC-7` 对应 `zhong hua ren min gong he guo`。真机日志见 [SCLOG.s](../SCLOG.s)。

SCFast 可以与原应用并存。点候选上屏，双箭头展开候选，清空拼音后点右侧退出按钮。图标启动时输入结果保存在 SCText。真机数据覆盖 SCBench 两个查询引擎，SCFast 界面交互另在 20250915 G1 模拟器上试过。
