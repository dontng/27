# 肖四 HTML 试卷

打开 [index.html](index.html) 进入四套目录。每套均为独立 HTML，沿用 `x8/scripts/exam.css` 与 `tools/papers/exam.js` 内嵌样式与脚本，正文阅读不依赖外部资源。

生成命令：`python3 x4/scripts/build_html.py`。全部 152 题与逐页视觉校对后的 Markdown 逐题逐字核验，共 528 个选项标签和 20 道材料分析题；结果保存在 [scripts/html-verification.json](../scripts/html-verification.json)。

## 排版 PDF

四份同名 PDF 已由当前 HTML 通过 Chromium 打印导出，存放在 [`../pdf/`](../pdf/)：

- [第 1 套 PDF](../pdf/x4-01.pdf) · [HTML](x4-01.html)
- [第 2 套 PDF](../pdf/x4-02.pdf) · [HTML](x4-02.html)
- [第 3 套 PDF](../pdf/x4-03.pdf) · [HTML](x4-03.html)
- [第 4 套 PDF](../pdf/x4-04.pdf) · [HTML](x4-04.html)

导出命令：`PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH=/usr/bin/google-chrome node x4/scripts/print-pdfs.cjs`。导出哈希与参数记录见 [scripts/pdf-export.json](../scripts/pdf-export.json)。
