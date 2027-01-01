# 02 · String 指定位置覆写

这组最省事，连数据文件都不用传。把 [demo.ppl](demo.ppl) 贴进空白应用的 Main，检查后运行 `Overwrite()`，看看怎么把 `abcdefghij` 里面的 `defgh` 换成 `12345`。

```pascal
LOCAL src:="0123456789",dst:="abcdefghij";
dst(4):=src(2,5);
```

右边从第 2 个位置起取 5 个单元，左边从第 4 个位置开始写。结果是 `abc12345ij`，最后的 `ij` 还在。换成二进制数据也是一样的写法，一次写 256 个单元就搬了 512 字节。

## 跨页取一段数据

假设 `a` 和 `b` 是两页已读入的 String，每页 8192 个单元。要从 `a` 的尾部和 `b` 的开头各取 1024 个单元，先从足够长的串里截出 2048 个单元占好位置。

```pascal
dst:=a(1,2048);
dst(1):=a(7169,1024);
dst(1025):=b(1,1024);
```

既然后面每个位置都要重新写一遍，第一行随便从哪儿截都行，只要够长。PakBench 的 `Cross` 连读两个文件、准备目标串、切片和写入一起测，花了 11.667 ms。

## 为什么单独测零值

想看看自己机器上的加号会不会丢数据，试试 `JoinBinary()`。我给它放了两段以零开头的短串，各四个单元。返回的前两个数分别是相加和覆写后的长度，第三个数是写进去的 65535。如果覆写后有任何一个数对不上，函数就返回空列表。

换成 [PakBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/03-afiles-list/PakBench/PakBench.hpappdir.zip) 里的大样本，两段各 2048 个单元，加完长度竟然是 0，所以 `PlusNUL` 那行没记速度。换成 `WriteNUL` 和 `BitJoin` 就都对了，分别用了 1.076 和 2.590 ms。后一种是用 BITXOR 做个全零的底串，再用 ROTATE 和 BITOR 把两段拼起来。[这几种拼法的源码](../03-afiles-list/PakBench/PakBench.ppl)

## 别忽略旧引用

[SCBench](https://raw.githubusercontent.com/XOyukishiroOX/HP-Prime-PPL-Lab/main/01-afiles-string/SCBench/SCBench.hpappdir.zip) 里还有一组我觉得挺有意思，按 64 个单元一块复制 16 KiB，每次写之前多留一份旧串的引用会怎样？

直接覆写要 18.167 ms，留着旧串就变成了 58 ms。`Shared64` 那组也算了额外赋值和最后一次旧值检查，光凭这两个数还看不出固件内部复制了多少数据。具体可以翻 [brCopy](../01-afiles-string/SCBench/bench.ppl)，正式测速前把样本中唯一的零换掉了，免得加号那组少拼一块。
