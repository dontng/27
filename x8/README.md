# 肖八（x8/）总入口

[返回仓库总入口](../README.md) · [**张修齐《冲刺十页纸》**](zhang/ten-pages/README.md) · [历年真题（papers/）](../papers/README.md)

---

## 一、考前高频入口（平时只看这 4 块）

| 入口 | 用途与当前进度 |
| :--- | :--- |
| [**选择题抢分底牌 & 分卷 v4（guide/）**](guide/README.md) | [**考前抢分底牌（全 8 套）**](guide/must-grab-cheatsheet.md) · [可迁移逻辑总表](guide/v4-logic-index.md) · [训练 SOP](guide/mc-sop.md) · 全 8 套 v4（共 264 题，第 1～4 套含实刷盘口，第 5～8 套已融合张修齐精讲） |
| [**分析题五题位通关手册（analysis-writing/）**](analysis-writing/README.md) | [**34 马原**](analysis-writing/q34.md) · [**35 新思想**](analysis-writing/q35.md) · [**36 史纲**](analysis-writing/q36.md) · [**37 思法**](analysis-writing/q37.md) · [**38 当代**](analysis-writing/q38.md)（每份含 8 套总表、保底骨架与折叠盲练） |
| [**本人实刷记录与复盘（records/）**](records/README.md) | 已归档第 1～4 套手写卷（`15 → 18 → 19 → 24/50`）、官方校准逐题记录与错题复盘 |
| [**张修齐肖八精讲笔记（zhang/）**](zhang/README.md) | 全 8 套去水清洗与正答核验笔记（264/264 题对齐），原件已统一归档于 `zhang/sources/` 并附 SHA256 清单 |

> 历史淘汰的 `guide` v1/v2/v3 旧稿与早期 `solutions/` 实验目录已从工作树移除，均完整保留于 Git 历史中。

---

## 二、原卷、排版与官方答案（按需查阅）

- **参考答案速查**：[answers/README.md](answers/README.md)（每套 33 题共 264 题，含原表截图与 `keys.json`）
- **网页交互试卷**：[html/index.html](html/index.html)（支持分列、答题留白切换与打印）
- **原版完整答案解析 PDF**：[pdf/27肖八答案及解析-完整版.pdf](pdf/27肖八答案及解析-完整版.pdf)

| 套卷 | 排版 PDF | 题目 Markdown | 官方解析 OCR | v4 逐题指南 | 张修齐精讲 |
| :---: | :--- | :--- | :--- | :--- | :--- |
| 第 1 套 | [x8-01.pdf](pdf/x8-01.pdf) | [x8-01.md](md/x8-01.md) | [x8-01-answer.md](md/x8-01-answer.md) | [x8-01-v4.md](guide/x8-01-v4.md) | [zhang/01](zhang/notes/x8-01.md) |
| 第 2 套 | [x8-02.pdf](pdf/x8-02.pdf) | [x8-02.md](md/x8-02.md) | [x8-02-answer.md](md/x8-02-answer.md) | [x8-02-v4.md](guide/x8-02-v4.md) | [zhang/02](zhang/notes/x8-02.md) |
| 第 3 套 | [x8-03.pdf](pdf/x8-03.pdf) | [x8-03.md](md/x8-03.md) | [x8-03-answer.md](md/x8-03-answer.md) | [x8-03-v4.md](guide/x8-03-v4.md) | [zhang/03](zhang/notes/x8-03.md) |
| 第 4 套 | [x8-04.pdf](pdf/x8-04.pdf) | [x8-04.md](md/x8-04.md) | [x8-04-answer.md](md/x8-04-answer.md) | [x8-04-v4.md](guide/x8-04-v4.md) | [zhang/04](zhang/notes/x8-04.md) |
| 第 5 套 | [x8-05.pdf](pdf/x8-05.pdf) | [x8-05.md](md/x8-05.md) | [x8-05-answer.md](md/x8-05-answer.md) | [x8-05-v4.md](guide/x8-05-v4.md) | [zhang/05](zhang/notes/x8-05.md) |
| 第 6 套 | [x8-06.pdf](pdf/x8-06.pdf) | [x8-06.md](md/x8-06.md) | [x8-06-answer.md](md/x8-06-answer.md) | [x8-06-v4.md](guide/x8-06-v4.md) | [zhang/06](zhang/notes/x8-06.md) |
| 第 7 套 | [x8-07.pdf](pdf/x8-07.pdf) | [x8-07.md](md/x8-07.md) | [x8-07-answer.md](md/x8-07-answer.md) | [x8-07-v4.md](guide/x8-07-v4.md) | [zhang/07](zhang/notes/x8-07.md) |
| 第 8 套 | [x8-08.pdf](pdf/x8-08.pdf) | [x8-08.md](md/x8-08.md) | [x8-08-answer.md](md/x8-08-answer.md) | [x8-08-v4.md](guide/x8-08-v4.md) | [zhang/08](zhang/notes/x8-08.md) |

---

## 三、构建脚本与校验记录（低频维护区）

- 全部 OCR 校订、HTML/PDF 排版导出、逐字稿提取与校验脚本均存放于 `scripts/`：
  - `scripts/extract_zhang.py`：解析 `x8/zhang/sources/` 全部 8 份肖八逐字稿并更新 `x8/zhang/manifest.json`。
  - `scripts/extract_ten_pages.py`：解析 `x8/zhang/ten-pages/sources/` 全部 6 份十页纸逐字稿并更新 `x8/zhang/ten-pages/manifest.json`。
  - `scripts/build_html.py` / `scripts/export_pdf.py` / `scripts/build_analysis_by_question.py`：生成试卷 HTML、PDF 与分析题题位手册。
- 校订与版式复核记录：[第二轮复核报告](scripts/audit/round2.md) · [HTML 版式复核](scripts/html-layout-review.md)。
