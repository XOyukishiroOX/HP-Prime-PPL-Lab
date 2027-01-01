# HP Prime PPL Lab

在 G1 上敲个 `zhongguo`，光等输入法把候选词列出来就得将近 3 秒。我翻了下 [LCD 的 SuperChinese](https://github.com/lcd-xvii/super-chinese)，发现这一次查词要调 130 次 `AFilesB`，其中 126 次每次只读 3 个字节。

既然词库本来就是在电脑上做的，能不能提前把数据排好，让 Prime 读进来就能用？顺着这个想法试下去，后来连打包图片、拿 PNG 存字库也一起折腾了。下面这几个例子都可以拿自己的数据试。

[读 String](01-afiles-string/) · [分块覆写](02-string-overwrite/) · [打包 List](03-afiles-list/) · [从内存解码图片](04-image-decode/) · [用 PNG 存数据](05-png-data/) · [全部 56 项成绩](RESULTS.md)

## 想在自己的机器上跑一下？

点下面的文件名就能下载。三个包都能单独用，解压后用 HP Connectivity Kit 把整个 `.hpappdir` 文件夹传进去就行。计算器上跑的都是纯 PPL，只有自己打包数据、重新构建或者整理日志时才用得上电脑端的 Python。

| 下载 | 可以试什么 |
| --- | --- |
| [SCBench.hpappdir.zip](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCBench.hpappdir.zip) | 测读文件、拼字符串和输入法查词，20 项，结果存到 `SCLOG.s` |
| [PakBench.hpappdir.zip](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip) | 测文件头、二进制拼接、分页、图片解码和 PNG 解压，36 项，结果存到 `PAKLOG.s` |
| [SCFast.hpappdir.zip](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCFast.hpappdir.zip) | 直接试改过的 SuperChinese 输入法，和原版可以一起装 |

两个测速程序都是按 **Enter** 开始，跑完用左右键翻页，Enter 换单位，Esc 退出。想留成绩的话，先切到别的应用，再把刚才那个应用目录导回电脑。下次开跑会覆盖同名日志。要是打开只有一张白页，按 Shift + 1 进 Main，点一下“检查”，退出后重新打开应用。

只想看某个写法，可以直接翻对应目录里的 `demo.ppl`，把它放进空白应用的 Main，带上同目录说明里列的样本，检查后调用示例函数就行。

## 1. 同样读 16 KiB，怎么会差出 484.67 倍？

以前读字库，我用 `AFilesB` 拿到一串字节，再把每两个字节拼成一个汉字。16 KiB 的字库，这个循环就要跑 8192 遍。后来想到，既然 Prime 能把自己存过的 String 原样读回来，干脆让电脑照着这个格式写一份。

拿 [demo.s](01-afiles-string/demo.s) 来说，整个文件只有 18 个字节，里面依次放了“中”、0、65535 和“国”。计算器上写一句 `s:=AFiles("demo.s");` 就读完了，`s[1]` 得到 20013，`s[2]` 是 0，后面的两个数也都在。[文件头怎么写，点这里看](01-afiles-string/)

| SCBench 项目 | AFilesB 路径 | AFiles 路径 | A/B |
| --- | ---: | ---: | ---: |
| 只读 16 KiB | 94.50 ms | 5.263 ms | 17.95× |
| 只读 32 KiB | 191 ms | 9.364 ms | 20.40× |
| 只读 64 KiB | 411 ms | 17.667 ms | 23.26× |
| 读 16 KiB，最后得到相同的 String | 2593 ms | 5.350 ms | 484.67× |

这里我特意把“读完文件”和“拿到能用的 String”分开测了。前三行用 `AFilesB` 时每次读 4096 字节，下一块直接覆盖上一个列表，`AFiles` 则一次读完整个 String。到了最后一行，两边才都要交出一模一样的 8192 个数。

所以光读 16 KiB 差了约 18 倍，把那 8192 次合并也算进去，才有了 **484.67 倍**。

### 如果只想读中间 4 KiB 呢？

`AFiles` 一次会把整个对象读进来。我把大文件拆成每页 16 KiB，读过的那一页先留着。比如跳过开头 4096 字节，再取 4096 字节，写成 `page(2049,2048)` 就行。一个单元占两个字节，下标从 1 开始，所以起点要加一。

| 同样取出 4 KiB String | 单次耗时 |
| --- | ---: |
| AFilesB 读 4 KiB，循环合并字节 | 651 ms |
| AFiles 读 16 KiB，再切片 | 6.125 ms |
| 已在内存中，直接切片 | 0.510 ms |
| 已在内存中，MID | 0.545 ms |
| 已在内存中，从 List 取第 2 项 | 0.517 ms |

有意思的是，就算多读了 12 KiB，整页读进来再切也只花了 6.125 ms。同一页接着用，切一次大约半毫秒。后面三行的页或列表都已经在内存里了，估算第一次读取要多久时，记得把读页也算上。[奇数偏移和跨页的处理](01-afiles-string/#页内偏移)

## 2. 拼字符串，什么时候用加号就够了？

先看一句我后来用得挺多的写法，`dst(4):=src(2,5);`。假设 `src` 是 `0123456789`，`dst` 是 `abcdefghij`，执行完 `dst` 就变成了 `abc12345ij`。从第 4 个位置起覆盖 5 个单元，末尾的 `ij` 还在。

我拿同一段 16 KiB 的数据试了几种块长。加号那组从空串开始往后拼，覆写那组先截出一个足够长的目标串，再分块往里填，准备目标串的时间也算进去了。

| 每次复制多少个 16 位单元 | 总循环次数 | 用加号拼接 | 预分配后覆写 | A/B |
| ---: | ---: | ---: | ---: | ---: |
| 4 | 2048 | 895 ms | 262 ms | 3.42× |
| 16 | 512 | 224 ms | 67.5 ms | 3.32× |
| 64 | 128 | 57.5 ms | 18 ms | 3.19× |
| 256 | 32 | 15.429 ms | 5.882 ms | 2.62× |

看完这张表，很容易觉得以后都该用覆写。可我又拿两段普通文本试了一下，两段合计 8 KiB，只用一次加号花了 **0.495 ms**，先准备缓冲区再写两次反倒用了 **1.021 ms**。平时就拼两段文字，我还是直接用加号。

换成二进制数据就得小心了。两段各 2048 个单元，开头都是 0，加起来本该有 4096 个单元，结果长度居然是 **0**。要是跑 PakBench 看到 `PlusNUL` 那一行写着 `DIFF`，说的就是这件事。覆写和位运算拼接都保住了全部数据，分别用了 1.076 和 2.590 ms。

这里说的“原地”是指在指定位置覆盖内容。每次写之前多留一份旧串的引用，耗时也会变，光看写法没法断定固件内部有没有复制。[短例子和保留旧引用的对照](02-string-overwrite/)

## 3. 一堆小文件，能不能按编号取？

把几个 String 装进一个 List 就行。电脑上先写 8 字节的列表头，再把每个 String 连头带尾写进去。这里有个容易弄反的地方，**要让计算器读出来是第 1、2、3、4 项，文件里就得按 4、3、2、1 的顺序放**。读进来以后，`bag(2)` 就是第二项，省得自己再写张偏移表。

我在电脑上打包时一直用 `FF FF 02 00`，后来翻了下 G1 自己存的两份日志，开头却都是 `FF FF 12 00`。正好 List 也有两种头，索性搭配起来全试了一遍。每包装 4 段，每段 4 KiB。

| 外层文件头 | String 用 FF FF 02 00 | String 用 FF FF 12 00 |
| --- | ---: | ---: |
| FF FF 06 00 | 5.300 ms | 5.350 ms |
| FE FF 16 00 | 5.316 ms | 5.300 ms |

四种组合都能读，项数、顺序和里面 8192 个数也都对得上。至于头里其他标志位各是什么意思，我还没逐个弄清楚。读包时所有项都会进内存，图片多的话，我会按场景或章节分几包。[四个现成的包和打包命令](03-afiles-list/)

## 4. JPEG 前面也要写 PNG

打开 [pics.pak](04-image-decode/pics.pak)，第一项是 PNG，第二项是 JPEG。下面几行就能把两张图分别解到 G1 和 G2，最后一行画的是第一张。

```pascal
LOCAL pics;
pics:=AFiles("pics.pak");
G1:=pics(1);
G2:=pics(2);
BLIT_P(G0,0,0,G1);
```

关键在 String 开头那 8 个字节，`50 00 4E 00 47 00 00 00`。按 UTF-16LE 看就是 `PNG` 后面跟一个零，再往后才是图片文件原来的内容。**JPEG 用的也是这个标记**，不用换成 JPG。实际用的时候想显示哪一张，就取出那一项赋给 GROB。

| 320×240 测试图 | 直接读取图片文件 | 已读入的 String | 已读入的 List 取图 |
| --- | ---: | ---: | ---: |
| PNG | 78 ms | 84 ms | 84 ms |
| JPEG | 71.5 ms | 67.5 ms | 67.5 ms |

本来以为图提前读进内存，解起来总能快一点。拿这张 320×240 的图试下来，JPEG 省了 4 ms，PNG 倒多花了 6 ms。对我来说最方便的还是能按编号取图，中间不用再把图片写回文件。

表里只计到解出图片，没算 `BLIT_P` 画到屏幕上的时间，后两列也没算预先读包的时间。[两张原图和打包方法](04-image-decode/)

## 5. 把 8 KiB 压到 276 字节，读回来要多久？

比如要存一个“中”字，编码是 `0x4E2D`，那就把一个像素的颜色设成 `#004E2D`。红色留空，绿色放高八位，蓝色放低八位，`GETPIX_P` 读出来正好是原来那个数。这样一张 4096×1 的真彩色 PNG 就能装下 8192 字节。

我准备了两组一样大的数据，一组有重复规律，另一组基本是随机数。算上外面那层 String 包装，一组压到 276 字节，另一组反倒涨到了 9760 字节。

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

最费时间的地方是把像素一个个取回来。规律数据从内存解到 GROB 只要 **4.565 ms**，单独跑一遍 `GETPIX_P`、`MAKELIST` 和 `CHAR`，取回 4096 个数就花了 **175 ms**。从文件读到最后拿到 String，总共用了 215 ms，直接存原始 String 只要 4.2 ms。

所以，要是拿来存地图，每次只查几个格子，我会把图留在 GROB 里，查到哪儿就读哪个像素。要是每次都得把整页拿回来，还是直接存 String 省事。

表里每行单独计时，最后两行实测了从头到尾的耗时。还有个地方没弄明白，两个原始 String 文件明明一样大，读起来却分别用了 4.2 和 10.4 ms，这次日志里看不出原因。[样本和转换方法](05-png-data/)

## 回到开头那个 zhongguo

我把拼音索引和候选排序挪到电脑上做，同一组的词排在一起。计算器上保留最近读过的一页，找到范围以后，就能把一整段候选直接写进缓冲区。改完的输入法叫 [SCFast](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCFast.hpappdir.zip)，可以和原版一起装。

| 输入 | 原引擎 | 优化后 | 速度比 |
| --- | ---: | ---: | ---: |
| nihao | 570 ms | 15.857 ms | 35.95× |
| zhongguo | 2793 ms | 13 ms | 214.85× |
| z | 776 ms | 195 ms | 3.98× |

`zhongguo` 从快 3 秒降到了 13 ms，代价是词库从 221993 字节涨到了 834348 字节。再看只敲一个 `z` 的情况，一次能出来 432 个单字候选，把它们全列完还得 195 ms，所以输入法界面只取当前看得见的那几项。

测速时两边都会生成完整的候选列表，连每个候选用掉几个拼音字母也一起核对。这里的 214.85 倍算上了预建索引、排序、缓存和组装候选带来的变化，计时只到查词结束，不含键盘和绘图。[查词源码](01-afiles-string/SCBench/fast.ppl) · [词库转换](01-afiles-string/SCBench/dictionary.py)

## 这些数是怎么算的

用的是同一台 **HP Prime G1**，固件 **20260909-backdoorfix**。两份日志分别是 [SCLOG.s](01-afiles-string/SCLOG.s) 和 [PAKLOG.s](03-afiles-list/PAKLOG.s)，文件里只记成绩，机型和固件另记。SCBench 的 20 项全部通过，PakBench 跑完 36 项，唯一一处差异就是前面提到的含零拼接。

先核对结果，预热后定好每轮跑几次，再正式测三轮。比如 `ToStr16K` 用 AFiles 那组每轮跑 20 次，三轮分别用了 107、106、107 ms，取中间的 107 除以 20，单次就是 5.35 ms。算倍数时用没四舍五入的数，1 KiB 按 1024 字节算，1 MB/s 按每秒 1000000 字节算。循环和函数调用都算时间，校验、画界面和存日志不算。

<details>
<summary>自己复算日志或重新打包</summary>

在仓库根目录用 Python 3.12 运行。第一条命令直接复算仓库里的成绩，第二条换成你自己导出的日志路径，还能只传其中一份。

```sh
python results.py
python results.py SCLOG.s PAKLOG.s -o my-results.md
python pack.py --help
python 01-afiles-string/SCBench/build.py
python 01-afiles-string/SCBench/verify.py
python -m pip install Pillow==10.4.0
python 03-afiles-list/PakBench/build.py --compiled
```

日志复算和普通打包只用标准库，构建 PakBench 或把数据转成 PNG 才用到 Pillow。构建结果在各自的 `dist/` 里。修改过 PakBench 源码的话，把最后一行的 `--compiled` 去掉，再到计算器里检查 Main。

三个应用和五份 `demo.ppl` 都通过了 `20250915` 和 `20260909-backdoorfix` 的离线 PPL 编辑器检查。上面的真机成绩来自两个测速程序，SCFast 键盘交互只在 20250915 的 G1 模拟器上试过。

[SCBench 和 SCFast 的来源与构建说明](01-afiles-string/SCBench/) · [GPL v3 原文](01-afiles-string/SCBench/COPYING) · [PakBench 各项怎么测](03-afiles-list/PakBench/)

</details>
