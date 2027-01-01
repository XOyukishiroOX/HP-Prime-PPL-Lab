# HP Prime PPL Lab

最初只是想弄明白，为什么 SuperChinese 查一次 `zhongguo` 要等将近 3 秒。把读词库和拼字符串拆开测了测，后来又试了图片打包和 PNG 解压。计算器上跑的都是纯 PPL。

| 实验 | 测了什么 |
| --- | --- |
| [01 · AFiles 直接读 String](01-afiles-string/) | 读 16 KiB，时间花在读文件还是合并字节上？ |
| [02 · String 块覆写](02-string-overwrite/) | 对比一次拼接和循环拼接，顺便试试加号遇到零会怎样 |
| [03 · AFiles 直接读 List](03-afiles-list/) | 把四段数据装进一个文件，核对顺序和两种列表头 |
| [04 · PNG 和 JPEG 内存解码](04-image-decode/) | 同一张图，分别从文件、String 和 List 解码 |
| [05 · 用 PNG 存二进制数据](05-png-data/) | 8 KiB 压到 276 字节，读回来要多久？ |

**下载**　[SCBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCBench.hpappdir.zip)（读写与查词） · [PakBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip)（打包与解码） · [SCFast](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCFast.hpappdir.zip)（优化版输入法）

解压后用 HP Connectivity Kit 传入整个 `.hpappdir` 文件夹。两个测速程序都按 Enter 开始，结束后自动保存日志。

**HP Prime G1 · 20260909-backdoorfix**　[56 项实测结果](RESULTS.md) · [SuperChinese 优化过程](01-afiles-string/SCBench/) · [打包工具](pack.py)
