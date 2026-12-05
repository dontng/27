# 肖四（x4/）总入口

[返回仓库总入口](../README.md) · [肖八（x8/）](../x8/README.md) · [历年真题（papers/）](../papers/README.md)

---

## 试题、网页交互与排版 PDF

- **网页交互试卷**：[html/index.html](html/index.html)（沿用肖八及真题考场版式，支持选项自适应分列、答题留白切换与打印）
- **原卷逐页校对**：全部 4 套共 152 题（单选 64 · 多选 68 · 材料分析 20）均经 42 页扫描原图逐页视觉校对并完成 HTML 往返逐字核验与 PDF 全文核验。

| 套卷 | 排版 PDF | 网页 HTML | 题目 Markdown | 校对记录 |
| :---: | :--- | :--- | :--- | :--- |
| 第 1 套 | [x4-01.pdf](pdf/x4-01.pdf)（10 页） | [x4-01.html](html/x4-01.html) | [x4-01.md](md/x4-01.md) | [x4-01-audit.md](scripts/audit/x4-01-audit.md) |
| 第 2 套 | [x4-02.pdf](pdf/x4-02.pdf)（10 页） | [x4-02.html](html/x4-02.html) | [x4-02.md](md/x4-02.md) | [x4-02-audit.md](scripts/audit/x4-02-audit.md) |
| 第 3 套 | [x4-03.pdf](pdf/x4-03.pdf)（11 页） | [x4-03.html](html/x4-03.html) | [x4-03.md](md/x4-03.md) | [x4-03-audit.md](scripts/audit/x4-03-audit.md) |
| 第 4 套 | [x4-04.pdf](pdf/x4-04.pdf)（11 页） | [x4-04.html](html/x4-04.html) | [x4-04.md](md/x4-04.md) | [x4-04-audit.md](scripts/audit/x4-04-audit.md) |

---

## 构建脚本与校验记录

- `scripts/build_html.py`：复刻 `x8/scripts/exam.css` 与 `tools/papers/exam.js`，从 `x4/md/` 生成独立 HTML 试卷并做逐题往返文本核验（结果见 [html-verification.json](scripts/html-verification.json)）。
- `scripts/print-pdfs.cjs`：使用 Chromium（Playwright）按打印样式导出 A4 排版 PDF 到 `x4/pdf/`（结果见 [pdf-export.json](scripts/pdf-export.json)）。
