# 肖四（x4/）总入口

[返回仓库总入口](../README.md) · [肖八（x8/）](../x8/README.md) · [历年真题（papers/）](../papers/README.md)

---

## 一、考前核心入口

| 入口 | 用途与内容 |
| :--- | :--- |
| [**分析题终极实战手册（analysis/）**](analysis/README.md) | [**34 马原**](analysis/q34.md) · [**35 新思想**](analysis/q35.md) · [**36 史纲**](analysis/q36.md) · [**37 思法**](analysis/q37.md) · [**38 当代**](analysis/q38.md)（全 4 套 20 题 40 问满配拆解：官方视觉校对参考答案 + 十页纸模板 + 抠材料改写 + 考场范文） |
| [**网页交互试卷（html/）**](html/index.html) | 沿用肖八及真题考场版式，支持选项自适应分列、答题留白切换与打印（含四套试题 + 两份配套附录） |
| [**配套附录（背诵提纲 + 时政加练）**](html/appendix-1-outline.html) | 附录一 [分析题背诵提纲 HTML](html/appendix-1-outline.html) / [PDF](pdf/appendix-1-outline.pdf)（支持重点词遮挡自测） · 附录二 [时政补漏加练包 HTML](html/appendix-2-shizheng.html) / [PDF](pdf/appendix-2-shizheng.pdf)（17 题 + 2 篇补漏 + 答案简析） |
| [**原版 PDF 归档（pdf/）**](pdf/) | [原版试题 PDF](pdf/2027肖秀荣《4套卷》-试题.pdf) · [原版答案解析 PDF](pdf/2027肖秀荣《4套卷》-答案解析.pdf) · [原版附录 PDF](pdf/附录.pdf) |

---

## 二、分套试卷、配套附录、排版 PDF 与校对记录

> 全部 4 套共 152 题（单选 64 · 多选 68 · 材料分析 20）已对照 42 页扫描原卷复核，并完成 HTML 逐题文本比对与 PDF 全文核验（见[第二轮校对记录](scripts/audit/round-2.md)）。配套附录已对照 23 页扫描原卷完成双轮逐页视觉校对（见[附录校对记录](scripts/audit/appendix-audit.md)）。

| 内容 | 排版 PDF | 网页 HTML | 源文件 Markdown | 校对记录 |
| :---: | :--- | :--- | :--- | :--- |
| 第 1 套 | [x4-01.pdf](pdf/x4-01.pdf)（11 页） | [x4-01.html](html/x4-01.html) | [x4-01.md](md/x4-01.md) | [x4-01-audit.md](scripts/audit/x4-01-audit.md) |
| 第 2 套 | [x4-02.pdf](pdf/x4-02.pdf)（10 页） | [x4-02.html](html/x4-02.html) | [x4-02.md](md/x4-02.md) | [x4-02-audit.md](scripts/audit/x4-02-audit.md) |
| 第 3 套 | [x4-03.pdf](pdf/x4-03.pdf)（11 页） | [x4-03.html](html/x4-03.html) | [x4-03.md](md/x4-03.md) | [x4-03-audit.md](scripts/audit/x4-03-audit.md) |
| 第 4 套 | [x4-04.pdf](pdf/x4-04.pdf)（12 页） | [x4-04.html](html/x4-04.html) | [x4-04.md](md/x4-04.md) | [x4-04-audit.md](scripts/audit/x4-04-audit.md) |
| 附录一 · 背诵提纲 | [appendix-1-outline.pdf](pdf/appendix-1-outline.pdf)（13 页） | [appendix-1-outline.html](html/appendix-1-outline.html) | [appendix-1-outline.md](md/appendix-1-outline.md) | [appendix-audit.md](scripts/audit/appendix-audit.md) |
| 附录二 · 时政加练 | [appendix-2-shizheng.pdf](pdf/appendix-2-shizheng.pdf)（5 页） | [appendix-2-shizheng.html](html/appendix-2-shizheng.html) | [appendix-2-shizheng.md](md/appendix-2-shizheng.md) | [appendix-audit.md](scripts/audit/appendix-audit.md) |

---

## 三、构建脚本与校验记录

- `scripts/build_html.py`：复刻 `x8/scripts/exam.css` 与 `tools/papers/exam.js`，从 `x4/md/` 生成四套独立 HTML 试卷并做逐题往返文本核验（结果见 [html-verification.json](scripts/html-verification.json)）。
- `scripts/print-pdfs.cjs`：使用 Chromium（Playwright）按打印样式导出四套 A4 排版 PDF 到 `x4/pdf/`（结果见 [pdf-export.json](scripts/pdf-export.json)）。
- `scripts/build_appendix.py`：沿用完全相同的 `x8/scripts/exam.css` 字体与样式，将附录一（分析题背诵提纲）与附录二（时政补漏加练包）生成独立 HTML 并做逐字往返核验（结果见 [appendix-verification.json](scripts/appendix-verification.json)）。
- `scripts/print_appendix_pdfs.py`：使用 Chromium（Playwright）验证 390px/1280px 无横向溢出并导出两份附录 A4 排版 PDF 到 `x4/pdf/`（结果见 [appendix-pdf-export.json](scripts/appendix-pdf-export.json)）。
