# 肖四附录双轮逐页视觉校对记录

底本为[仓库原版附录扫描 PDF](../../pdf/附录.pdf)（共 23 页，原书第 87—108 页 + 封面），SHA-256 见 [appendix-verification.json](../appendix-verification.json)。

## 一、原卷页码与产物映射

| 附录部分 | 原 PDF 页 | 原书页码 | 内容规模 | 源文件 Markdown | 网页 HTML | 排版 PDF |
| :--- | :---: | :---: | :--- | :--- | :--- | :--- |
| 封面 | 1 | — | 封面与二维码（不纳入正文） | — | — | — |
| 附录一 · 分析题背诵提纲 | 2—18 | 87—103 | 第 34—38 题 × 4 套（20 题 40 问、105 条要点） | [appendix-1-outline.md](../../md/appendix-1-outline.md) | [appendix-1-outline.html](../../html/appendix-1-outline.html) | [appendix-1-outline.pdf](../../pdf/appendix-1-outline.pdf) |
| 附录二 · 时政补漏加练包 | 19—23 | 104—108 | 17 题（单选 7 · 多选 10）+ 2 篇补漏 + 答案及简析 | [appendix-2-shizheng.md](../../md/appendix-2-shizheng.md) | [appendix-2-shizheng.html](../../html/appendix-2-shizheng.html) | [appendix-2-shizheng.pdf](../../pdf/appendix-2-shizheng.pdf) |

## 二、双轮视觉校对过程与修订汇总

- **第一轮（300 DPI 原图逐页直录）**：通过 `pdftoppm -png -r 300` 将 23 页高分辨率扫描件转为逐页 PNG，直接目视转写为结构化 Markdown，保留原书题号、分层编号（`❶❷❸❹`、`（a）（b）（c）（d）`）、题型标签（单选/多选）、两处「时政补漏」知识框、全部 17 题答案与 3 条简析，以及全部加粗重点词。首轮自检即修正卷（一）第 37 题（1）❶ 处一字形近误录（`自已` → `自己`）。
- **第二轮（双独立审校员逐页像素级复核）**：
  - **审校组 A（PDF 第 2—12 页，原书第 87—97 页）**：11 页全部正文汉字、标点符号、编号均 **0 错字、0 漏字、0 多字、0 标点错误**；检出 1 处换行格式（卷一第 35 题（1）❷ 补齐 Markdown 硬换行）及 46 处楷体/黑体加粗起止边界差异（含 4 处句末句号边界），已全部逐处对齐原书。
  - **审校组 B（PDF 第 13—23 页，原书第 98—108 页）**：11 页全部正文文字、标点、题号、单选/多选标签、选项 A–D、两篇时政补漏文本、全部 17 题答案（1.B、2.A、3.ABC、4.ABCD、5.A、6.A、7.ABCD、8.ABCD、9.ABCD、10.ABCD、11.ABC、12.A、13.C、14.ABCD、15.ABCD、16.ABCD、17.A）及第 12/13/17 题简析（含对肖八卷次题号引用）均 **0 错误**；检出附录一 22 处加粗起止差异及附录二两处「时政补漏」框内重点句加粗，已全部逐处对齐原书。

## 三、HTML 与 A4 PDF 导出核验

- **样式与字体一致性**：`x4/scripts/build_appendix.py` 直接复用 `x8/scripts/exam.css` 与 `tools/papers/exam.js`，脚本内断言 `--font-serif`、`--font-hei` 与 `tools/papers/exam.css` 逐字节一致，无 `-webkit-text-stroke`，所有 HTML 均为零外部依赖单文件。
- **往返文本核验**：Markdown → HTML 往返逐块比对全部 20 张背诵提纲卡片（40 问、105 条要点）及 17 道时政题（68 个选项）、2 个补漏框、17 条答案与 3 条简析，正文一字不差（详见 [appendix-verification.json](../appendix-verification.json)）。
- **响应式与打印导出核验**：Chromium 无头浏览器在 390px 与 1280px 宽度下分别验证两份 HTML 零横向溢出、零脚本报错；按 A4 纵向导出两份 PDF 后，经 `pdfinfo`、`pdftotext` 与 `pdftoppm` 逐页抽检，确认字体清晰、边框完整、时政卷选项自适应分列且答案及简析独立分页于末页（详见 [appendix-pdf-export.json](../appendix-pdf-export.json)）。
