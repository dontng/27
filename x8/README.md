# 肖八

八套试卷从《27肖八试题-完整版.pdf》（82页）按整页拆分，未裁正文、未重绘。正式识别结果使用 Markdown；逐页 OCR 和校验数据在 `scripts/_work/` 内保留。

| 套卷 | 原完整版页码 | 页数 | 排版 PDF | 题目 Markdown | 选择题解析 |
| --- | --- | --- | --- | --- | --- |
| 第一套 | 1—10 | 10 | [x8-01.pdf](pdf/x8-01.pdf) | [x8-01.md](md/x8-01.md) | [x8-01-answer.md](md/x8-01-answer.md) |
| 第二套 | 11—20 | 10 | [x8-02.pdf](pdf/x8-02.pdf) | [x8-02.md](md/x8-02.md) | [x8-02-answer.md](md/x8-02-answer.md) |
| 第三套 | 21—31 | 11 | [x8-03.pdf](pdf/x8-03.pdf) | [x8-03.md](md/x8-03.md) | [x8-03-answer.md](md/x8-03-answer.md) |
| 第四套 | 32—41 | 10 | [x8-04.pdf](pdf/x8-04.pdf) | [x8-04.md](md/x8-04.md) | [x8-04-answer.md](md/x8-04-answer.md) |
| 第五套 | 42—51 | 10 | [x8-05.pdf](pdf/x8-05.pdf) | [x8-05.md](md/x8-05.md) | [x8-05-answer.md](md/x8-05-answer.md) |
| 第六套 | 52—62 | 11 | [x8-06.pdf](pdf/x8-06.pdf) | [x8-06.md](md/x8-06.md) | [x8-06-answer.md](md/x8-06-answer.md) |
| 第七套 | 63—72 | 10 | [x8-07.pdf](pdf/x8-07.pdf) | [x8-07.md](md/x8-07.md) | [x8-07-answer.md](md/x8-07-answer.md) |
| 第八套 | 73—82 | 10 | [x8-08.pdf](pdf/x8-08.pdf) | [x8-08.md](md/x8-08.md) | [x8-08-answer.md](md/x8-08-answer.md) |

八份排版 PDF 和八份同名 Markdown 均已完成（原扫描件 `PDF/` 已移除，保留在 git 历史中）。每套38题（单选16题、多选17题、材料分析5题），共304题。原题、选项、材料和设问全部保留，不新增答案或解析。八套均已完成第一轮逐页内容校订，以及第二轮全文差异复核与原图重点核对。最新结果见[第二轮复核报告](scripts/audit/round2.md)，首轮过程见[第一轮报告](scripts/audit/README.md)。校订不等于逐字零误差。

## 选择题参考答案

[打开八套选择题答案目录](answers/README.md)。从用户提供的答案及解析PDF提取各卷“答案速查表”，每套33题，共264题；按套折叠展示单选、多选，并保留原表截图与PDF页码便于复核。原题区仍不夹入答案，`solutions/` 中的AI独立作答保持单独管理。

## 材料分析题

[分析题总入口与 4 行框模具](analysis-writing/README.md) · 按题位 5 份完整通关手册：[**34 马原**](analysis-writing/q34.md)（已并入全 8 套考前分级与肖八未覆盖真题盲区补漏） · [**35 新思想**](analysis-writing/q35.md) · [**36 史纲**](analysis-writing/q36.md) · [**37 思法**](analysis-writing/q37.md) · [**38 当代**](analysis-writing/q38.md)（每份均含本题位 8 套总表、保底骨架与折叠盲练）。

## 本人刷题与精讲资料

- [选择题训练与复盘安排](mc-sop.md)：明确知识依据、选项辨析与适用边界，按约40分钟安排做题、复盘与隔天验收。
- [**考前抢分底牌（全 8 套）**](guide/must-grab-cheatsheet.md) · [分卷逐题指南（guide/）](guide/README.md)：已完成全部 **第 1～8 套 v4**（共 264 题，其中第 1～4 套含实刷盘口、第 5～8 套已融合张修齐精讲干货并预留实刷回填）与第 1～3 套 v3 全选项表格查证版；收拢至多选防全选止血、必抢题保留 Markdown 视觉加速、1 分冷门新文件单选战略放手。
- [**张修齐精讲笔记（zhang/）**](zhang/README.md) · [**张修齐冲刺十页纸（zhang/ten-pages/）**](zhang/ten-pages/README.md)：已完成肖八 1～8 套直播带刷逐字稿清洗核验（264/264 题对齐），以及《冲刺十页纸》6 讲（马政经精讲+真题全解、时政重点九面、分析题前三页，共 21.4 万字）的目录规范整理、去水重构与深度注解，均附 SHA256 校验清单。
- [进入刷题记录](records/README.md)：已归档第 1～4 套真实手写卷（15 → 18 → 19 → 24/50）、官方校准逐题记录与复盘报告，与 `solutions/` 的 AI 候选解答分开管理。

## 真题样式 HTML

[打开八套试卷目录](html/index.html)。八套均从校订后的 Markdown 生成，沿用 `papers` 的 Times New Roman + 宋体正文、黑体标题及试卷布局。正文显示字号为16px，常规400字重；打印为11pt。每套HTML内嵌样式和脚本，可单独打开阅读、打印，也可切换分析题答题留白。

八份新排版PDF保存在 [`pdf/`](pdf/) 中；[逐套查看](html/README.md#排版pdf)。

[最新HTML版式复核](scripts/html-layout-review.md)：已修正选项、材料出处与设问的17处打印分页问题，HTML与PDF已同步更新。

## 脚本

- `scripts/extract_zhang.py`：解析 `x8/zhang/` 全部 8 份 Word OOXML 逐字稿，生成 `x8/zhang/manifest.json`（含 SHA256）与本地纯文本缓存。
- `scripts/export_pdf.py`：读取最新HTML和打印CSS，导出同目录同名PDF，核对全部正文并保存哈希。
- `scripts/build_html.py`：从校订 Markdown 生成八套独立 HTML，逐题核对正文字符及结构；样式来自 `scripts/exam.css`，交互复用 `tools/papers/exam.js`。
- `scripts/split_pdf.py`：依照已查看的八套卷边界拆分，并逐页比较渲染结果。
- `scripts/split-manifest.json`：输入SHA256、页码范围、各卷校验值及逐页一致性检查。
- `scripts/extract_pdf.py`：识别扫描页并生成同名 Markdown，复用项目已有习题190的标点规范化方法。

```bash
python3 x8/scripts/split_pdf.py /path/to/27肖八试题-完整版.pdf
python3 x8/scripts/extract_pdf.py x8/PDF/x8-0*.pdf --tessdata /path/to/tessdata
```

识别依赖 Python 3.10+、PyMuPDF、Tesseract 5 和 chi_sim 中文模型。逐页保存识别结果与源文件哈希，重复运行可续接未完成页；`--reuse-pages` 只从已有逐页原文重建 Markdown。

## 识别与检查

- 每套题号1—38连续；每套33道选择题各有ABCD四项，共1056个选项标签。
- 全部82页OCR原文存为逐页Markdown：`scripts/_work/x8-NN/raw.md`；正式阅读使用上方同名Markdown。
- 每套的`extraction.json`保留来源SHA256、页码映射、识别版本和低置信度位置；修正表绑定拆分PDF的SHA256，防止套用到其他版本。
- OCR漏掉的题号和①②③④组合题已对照原页修正，具体转写保留在各套修正表中。完整性检查不代表逐字正确，否定词、数字、专名等仍须结合原卷核对。
- `scripts/audit/reviewed-fixes.json`保存本轮逐条校订，重建Markdown时自动回放。
- 原始页TXT和逐页JSON仅作本地缓存，不作为正式入口；换环境时可由已提交的逐页Markdown与识别记录还原缓存。
