# HP Prime PPL Lab

这五项实验从 SuperChinese 的查词优化开始，先分别测试词库读取和字符串拼接，再将 Prime 的原生对象格式用于资源打包、图片解码和二进制数据压缩。计算器端均使用纯 PPL。

| 实验 | 测试内容 |
| --- | --- |
| [01 · AFiles 原生反序列化](01-afiles-string/) | 对比直接读入 String 与读取字节列表后再转换的耗时 |
| [02 · String 原地块覆写](02-string-overwrite/) | 比较不同块大小下的拼接速度，检查含零数据的完整性 |
| [03 · AFiles 读取 List](03-afiles-list/) | 验证元素顺序和四种文件头组合的兼容性 |
| [04 · PNG 和 JPEG 内存解码](04-image-decode/) | 比较从图片文件、内存中的 String 和 List 解码的耗时 |
| [05 · 用 PNG 存储二进制数据](05-png-data/) | 测量压缩后的文件大小、解码时间和整页还原时间 |

**下载**　[SCBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCBench.hpappdir.zip)（读写与查词） · [PakBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip)（打包与解码） · [SCFast](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCFast.hpappdir.zip)（优化版输入法）

解压后，用 HP Connectivity Kit 将整个 `.hpappdir` 文件夹传入计算器。在 SCBench 或 PakBench 中按 Enter 开始测试，程序会自动保存日志。

**HP Prime G1 · 20260909-backdoorfix**　[56 项实测结果](RESULTS.md) · [SuperChinese 优化过程](01-afiles-string/SCBench/) · [打包工具](pack.py)
