# 张修齐肖八精讲笔记（1～8 套去水清洗版）

[返回肖八总入口](../README.md) · [**冲刺十页纸（独立目录）**](../../ten-pages/README.md) · [v4 逐题指南](../guide/README.md) · [考前抢分底牌](../guide/must-grab-cheatsheet.md) · [第 34 题马原通关手册](../analysis-writing/q34.md)

本目录存放 27 肖八第 1～8 套直播带刷的原始 Word 逐字稿（已去除公众号水印名并统一归档至 `sources/`，共约 28.3 万字）以及去水清洗、纠错对齐后的结构化笔记 [`notes/`](notes/)。

## 使用边界

- 原始 Word 文件由语音识别生成，包含大量直播闲聊、唱歌、广告及同音错别字；`notes/x8-01.md` ～ `x8-08.md` 已对照原卷与官方解析完成清洗与正答核验。
- 老师讲法侧重考场直觉、口诀记忆、必抓/放手定级与真题对比；**本目录作为补充参考，不替代教材与官方答案解析**，凡涉及“秒杀/排除技巧”均须结合知识依据使用（详见 [mc-sop.md](../guide/mc-sop.md)）。

## 八套精讲笔记目录

| 套卷 | 去水清洗笔记 | 原逐字稿字数 | 对应 v4 指南 | 原卷 / 官方解析 |
| :---: | :--- | :---: | :--- | :--- |
| 第 1 套 | [notes/x8-01.md](notes/x8-01.md) | 36,685 | [x8-01-v4.md](../guide/x8-01-v4.md) | [原题](../md/x8-01.md) · [解析](../md/x8-01-answer.md) |
| 第 2 套 | [notes/x8-02.md](notes/x8-02.md) | 32,419 | [x8-02-v4.md](../guide/x8-02-v4.md) | [原题](../md/x8-02.md) · [解析](../md/x8-02-answer.md) |
| 第 3 套 | [notes/x8-03.md](notes/x8-03.md) | 34,805 | [x8-03-v4.md](../guide/x8-03-v4.md) | [原题](../md/x8-03.md) · [解析](../md/x8-03-answer.md) |
| 第 4 套 | [notes/x8-04.md](notes/x8-04.md) | 32,295 | [x8-04-v4.md](../guide/x8-04-v4.md) | [原题](../md/x8-04.md) · [解析](../md/x8-04-answer.md) |
| 第 5 套 | [notes/x8-05.md](notes/x8-05.md) | 34,203 | [x8-05-v4.md](../guide/x8-05-v4.md) | [原题](../md/x8-05.md) · [解析](../md/x8-05-answer.md) |
| 第 6 套 | [notes/x8-06.md](notes/x8-06.md) | 37,844 | [x8-06-v4.md](../guide/x8-06-v4.md) | [原题](../md/x8-06.md) · [解析](../md/x8-06-answer.md) |
| 第 7 套 | [notes/x8-07.md](notes/x8-07.md) | 37,146 | [x8-07-v4.md](../guide/x8-07-v4.md) | [原题](../md/x8-07.md) · [解析](../md/x8-07-answer.md) |
| 第 8 套 | [notes/x8-08.md](notes/x8-08.md) | 37,220 | [x8-08-v4.md](../guide/x8-08-v4.md) | [原题](../md/x8-08.md) · [解析](../md/x8-08-answer.md) |

## 提取脚本与校验清单

- 脚本：[`x8/scripts/extract_zhang.py`](../scripts/extract_zhang.py)（8 份原件虽前 4 份后缀为 `.doc`，底层均为 Word 2007+ OOXML 压缩包，脚本直接读取 `word/document.xml`）。
- 校验清单：[`manifest.json`](manifest.json)（记录全部 8 份原件的文件名、字节数、字符数与 SHA256 哈希）。
- 重建本地纯文本缓存（默认忽略于 `.gitignore` 的 `x8/zhang/_raw/`）：

```bash
python3 x8/scripts/extract_zhang.py
```
