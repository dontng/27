# 肖四（x4/）总入口

[返回仓库总入口](../README.md) · [肖八（x8/）](../x8/README.md) · [历年真题（papers/）](../papers/README.md)

---

## 一、考前核心入口

| 入口 | 用途与内容 |
| :--- | :--- |
| [**选择题 v4 考前主练版（guide/）**](guide/README.md) | [**第 1 套 v4**](guide/x4-01-v4.md) · [**第 2 套 v4**](guide/x4-02-v4.md) · [**第 3 套 v4**](guide/x4-03-v4.md) · [**第 4 套 v4**](guide/x4-04-v4.md)（融合原题、v3 逐项解析与张修齐高密度笔记，考前直达） |
| [**分析题终极实战手册（analysis/）**](analysis/README.md) | [**🎧 20 首随身听 MP3**](html/fast-audio.html) · [**🚀 极速过目版（fast/）**](analysis/fast/README.md)（[HTML](html/fast-analysis.html) / [PDF](pdf/fast-analysis.pdf)）· 原版长手册 [**34**](analysis/q34.md) · [**35**](analysis/q35.md) · [**36**](analysis/q36.md) · [**37**](analysis/q37.md) · [**38**](analysis/q38.md) |
| [**网页交互试卷（html/）**](html/index.html) | 沿用肖八及真题考场版式，支持选项自适应分列、答题留白切换与打印（含四套试题 + 两份配套附录 + 分析题极速版 + 随身听） |
| [**配套附录（背诵提纲 + 时政加练）**](html/appendix-1-outline.html) | 附录一 [分析题背诵提纲 HTML](html/appendix-1-outline.html) / [PDF](pdf/appendix-1-outline.pdf)（支持重点词遮挡自测） · 附录二 [时政补漏加练包 HTML](html/appendix-2-shizheng.html) / [PDF](pdf/appendix-2-shizheng.pdf)（17 题 + 2 篇补漏 + 答案简析） |
| [**原版答案与逐题解析（answers/）**](answers/README.md) | 四套 132 道选择题（已完成 OCR 清洗与四项逐项判定补全）与 20 道分析题参考答案，含原版页码与 [v4 指南](guide/README.md) |
| [**原版 PDF 归档（pdf/）**](pdf/) | [原版试题 PDF](pdf/2027肖秀荣《4套卷》-试题.pdf) · [原版答案解析 PDF](pdf/2027肖秀荣《4套卷》-答案解析.pdf) · [原版附录 PDF](pdf/附录.pdf) |
| [**张修齐肖四选择题精讲（zhang/）**](zhang/README.md) | 第 1～3 套逐题笔记（Gemini 高密度版）、复习重点与 [Word 原稿](zhang/sources/) |

---

## 二、分套试卷、配套附录、排版 PDF 与校对记录

> 全部 4 套共 152 题（单选 64 · 多选 68 · 材料分析 20）已对照 42 页扫描原卷复核，并完成 HTML 逐题文本比对与 PDF 全文核验（见[第二轮校对记录](scripts/audit/round-2.md)）。配套附录已对照 23 页扫描原卷完成双轮逐页视觉校对（见[附录校对记录](scripts/audit/appendix-audit.md)）。

| 内容 | 排版 PDF / 音频 | 网页 HTML | 源文件 Markdown | 校对记录 |
| :---: | :--- | :--- | :--- | :--- |
| 第 1 套 | [x4-01.pdf](pdf/x4-01.pdf)（11 页） | [x4-01.html](html/x4-01.html) | [x4-01.md](md/x4-01.md) | [x4-01-audit.md](scripts/audit/x4-01-audit.md) |
| 第 2 套 | [x4-02.pdf](pdf/x4-02.pdf)（10 页） | [x4-02.html](html/x4-02.html) | [x4-02.md](md/x4-02.md) | [x4-02-audit.md](scripts/audit/x4-02-audit.md) |
| 第 3 套 | [x4-03.pdf](pdf/x4-03.pdf)（11 页） | [x4-03.html](html/x4-03.html) | [x4-03.md](md/x4-03.md) | [x4-03-audit.md](scripts/audit/x4-03-audit.md) |
| 第 4 套 | [x4-04.pdf](pdf/x4-04.pdf)（12 页） | [x4-04.html](html/x4-04.html) | [x4-04.md](md/x4-04.md) | [x4-04-audit.md](scripts/audit/x4-04-audit.md) |
| 附录一 · 背诵提纲 | [appendix-1-outline.pdf](pdf/appendix-1-outline.pdf)（13 页） | [appendix-1-outline.html](html/appendix-1-outline.html) | [appendix-1-outline.md](md/appendix-1-outline.md) | [appendix-audit.md](scripts/audit/appendix-audit.md) |
| 附录二 · 时政加练 | [appendix-2-shizheng.pdf](pdf/appendix-2-shizheng.pdf)（5 页） | [appendix-2-shizheng.html](html/appendix-2-shizheng.html) | [appendix-2-shizheng.md](md/appendix-2-shizheng.md) | [appendix-audit.md](scripts/audit/appendix-audit.md) |
| 分析题极速过目 + 随身听 | [fast-analysis.pdf](pdf/fast-analysis.pdf) · [20 首单题 MP3](analysis/fast/audio/tracks/) | [fast-analysis.html](html/fast-analysis.html) · [随身听](html/fast-audio.html) | [analysis/fast/](analysis/fast/README.md) | [tracks/manifest.json](analysis/fast/audio/tracks/manifest.json) |

---

## 三、构建脚本与校验记录

- `scripts/build_html.py`：复刻 `x8/scripts/exam.css` 与 `tools/papers/exam.js`，从 `x4/md/` 生成四套独立 HTML 试卷并做逐题往返文本核验（结果见 [html-verification.json](scripts/html-verification.json)）。
- `scripts/print-pdfs.cjs`：使用 Chromium（Playwright）按打印样式导出四套 A4 排版 PDF 到 `x4/pdf/`（结果见 [pdf-export.json](scripts/pdf-export.json)）。
- `scripts/build_appendix.py`：沿用完全相同的 `x8/scripts/exam.css` 字体与样式，将附录一（分析题背诵提纲）与附录二（时政补漏加练包）生成独立 HTML 并做逐字往返核验（结果见 [appendix-verification.json](scripts/appendix-verification.json)）。
- `scripts/print_appendix_pdfs.py`：使用 Chromium（Playwright）验证 390px/1280px 无横向溢出并导出两份附录 A4 排版 PDF 到 `x4/pdf/`（结果见 [appendix-pdf-export.json](scripts/appendix-pdf-export.json)）。
- `scripts/build_fast_analysis.py` & `scripts/print_fast_pdf.py`：基于 `x4/analysis/fast/q34–q38-fast.md` 断言 100% 覆盖附录一原书采分词与口播稿零符号噪声，生成同款样式 HTML、纯口播稿及 A4 排版 PDF（结果见 [fast-analysis-verification.json](scripts/fast-analysis-verification.json)、[fast-analysis-pdf-export.json](scripts/fast-analysis-pdf-export.json)）。
- `scripts/build_fast_tracks.py`：使用 `edge-tts`（`zh-CN-XiaoxiaoNeural`）+ `ffmpeg` 按肖四卷一至卷四顺序为每道大题合成独立 MP3（共 20 首，存放在 `x4/analysis/fast/audio/tracks/`，带自然停顿与 ID3 标签）并生成网页随身听 `x4/html/fast-audio.html`（清单见 [tracks/manifest.json](analysis/fast/audio/tracks/manifest.json)）；另有 `scripts/build_fast_audio.py` 生成按题位合并的 5 份 Kokoro 离线分章长音频（清单见 [audio/manifest.json](analysis/fast/audio/manifest.json)）。
