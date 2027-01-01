# SCBench 和 SCFast

想在自己的 Prime 上比比速度，下载 **[SCBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCBench.hpappdir.zip)**。想试试改过的输入法，直接下 **[SCFast](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCFast.hpappdir.zip)** 就行。两个 ZIP 都是完整的应用，解压后用连接工具把整个 `.hpappdir` 文件夹拖到计算器里，不用先装原版。

SCBench 里有两套查词引擎，按 Enter 就能在同一台机器上跑一遍。等它跑完，用左右键翻页，按 Enter 换单位。退出后切到别的应用，再把目录里的 `SCLOG.s` 导出来，下次开跑会覆盖这份记录。

## 我改了哪些地方

原版是 LCD 写的 [SuperChinese](https://github.com/lcd-xvii/super-chinese)。我用的是 [2026 年 9 月 27 日发的纯 PPL 版](https://www.cncalc.org/thread-26065-1-1.html)，构建要用的原文件都放在 `LCD/` 里，按 [GNU GPL v3](COPYING) 分发。原始 SuperChinese.zip 的 SHA-256 为 `93ccc8624e9b030437f9092dd074877a44a3d671821aaee6e2550317706253c4`。

改动主要在查词这块。我把建索引和候选排序挪到了电脑上，计算器上只保留最近用过的词页，找到同一组的词就整段复制。输入法界面也改成了滚到哪儿取到哪儿。下面几份源码对应的是 2026 年 12 月 31 日这版。

| 源码 | 作用 |
| --- | --- |
| [dictionary.py](dictionary.py) | 解包原始词库，生成键表、元数据、单字池和 15 个词页 |
| [fast.ppl](fast.ppl) | 解析拼音，缓存一页词，按候选范围组装结果 |
| [bench.ppl](bench.ppl) | 预热、计时、候选逐项验证、显示结果和保存日志 |
| [build.py](build.py) | 拼装完整 Main，生成 SCBench 和 SCFast 两个应用 |
| [verify.py](verify.py) | 从原始字典独立重建分组，核对词条顺序、包内容和最终源码 |

自己编一份的话，在这里跑 `python build.py`，然后用 `python verify.py` 核对词库，两步都只用 Python 标准库。生成的两份 PPL 源码、应用目录和 ZIP 都在 `dist/` 下，和本目录里供下载的 ZIP 分开放。`evidence/` 保存了编辑器编译过的程序，只有里面的源码和这次生成的 Main 一致时才会复用。改了源码记得在计算器上重新检查。

看 [SCLOG.s](../SCLOG.s) 时，`Read` 和 `ToStr` 用的是同一份数据，区别是后者还要转成 String。`Load` 测重新初始化。两套引擎查词前都已经初始化过了，还要核对候选、每个候选用掉的拼音长度和按需取词的结果。日志里那个 `PRC-7` 就是 `zhong hua ren min gong he guo`。

SCFast 可以和原版一起装。点候选就能上屏，双箭头展开候选，清空拼音再点右侧的退出按钮。直接从应用图标打开的话，输入结果会留在 `SCText` 里。真机上测了两套引擎的查词结果和耗时，键盘界面只在 20250915 的 G1 模拟器上试过。
