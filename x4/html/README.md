# 肖四 HTML 试卷

打开 [index.html](index.html) 进入四套目录。每套均为独立 HTML，沿用 `x8/scripts/exam.css` 与 `tools/papers/exam.js` 内嵌样式与脚本，正文阅读不依赖外部资源。

生成命令：`python3 x4/scripts/build_html.py`。全部 152 题与逐页视觉校对后的 Markdown 逐题逐字核验，共 528 个选项标签和 20 道材料分析题；结果保存在 [scripts/html-verification.json](../scripts/html-verification.json)。

## 排版 PDF

四份同名 PDF 已由当前 HTML 通过 Chromium 打印导出，存放在 [`../pdf/`](../pdf/)：

- [第 1 套 PDF](../pdf/x4-01.pdf) · [HTML](x4-01.html)
- [第 2 套 PDF](../pdf/x4-02.pdf) · [HTML](x4-02.html)
- [第 3 套 PDF](../pdf/x4-03.pdf) · [HTML](x4-03.html)
- [第 4 套 PDF](../pdf/x4-04.pdf) · [HTML](x4-04.html)
- [附录一 · 分析题背诵提纲 PDF](../pdf/appendix-1-outline.pdf) · [HTML](appendix-1-outline.html)
- [附录二 · 时政补漏加练包 PDF](../pdf/appendix-2-shizheng.pdf) · [HTML](appendix-2-shizheng.html)
- [分析题极速过目版 + 口播稿 PDF](../pdf/fast-analysis.pdf) · [HTML](fast-analysis.html) · [🎧 随身听 20 首 MP3](fast-audio.html)

试卷导出命令：`PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH=/usr/bin/google-chrome node x4/scripts/print-pdfs.cjs`（记录见 [scripts/pdf-export.json](../scripts/pdf-export.json)）。

附录生成与导出命令：`python3 x4/scripts/build_appendix.py` 与 `python3 x4/scripts/print_appendix_pdfs.py`（核验与导出记录见 [scripts/appendix-verification.json](../scripts/appendix-verification.json)、[scripts/appendix-pdf-export.json](../scripts/appendix-pdf-export.json)）。

分析题极速版与随身听命令：`python3 x4/scripts/build_fast_analysis.py`、`python3 x4/scripts/print_fast_pdf.py` 与 `python3 x4/scripts/build_fast_tracks.py`（核验与导出记录见 [scripts/fast-analysis-verification.json](../scripts/fast-analysis-verification.json)、[scripts/fast-analysis-pdf-export.json](../scripts/fast-analysis-pdf-export.json)、[analysis/fast/audio/tracks/manifest.json](../analysis/fast/audio/tracks/manifest.json)）。
