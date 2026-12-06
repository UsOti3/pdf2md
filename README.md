# pdf2md

> **English Overview**
>
> Local, privacy-first **PDF-to-Markdown CLI for LLMs** built to preserve CJK text cleanly without cloud uploads.
> - **Tiered Fallback Pipeline**: Probes the first 3 pages (~1s) for text density (`< 50 chars/page`), broken CJK Unicode CMap (`< 5%` CJK ratio), and image coverage (`> 80%`), then routes automatically to either the fast native extractor (`pymupdf4llm`) or local OCR (`ocrmypdf` + Tesseract + Ghostscript).
> - **Structured Outputs & Telemetry**: Emits clean `<name>.md` plus a single-line JSONL sidecar `<name>.log` recording strategy, probe metrics, timings, and warnings; supports `--dry-run`, `--force-ocr`, `--no-ocr`, and batch globs.
> - **Quick Start**: `pip install -e .` then `pdf2md report.pdf` (43+ unit tests, MIT licensed).
>
> *(Full documentation in Chinese below.)*

把 PDF 变成电脑和 AI 能读懂的文字(Markdown),**中文一个字都不丢**。

为医疗报告、企业制度、市场研究、财务报表而生 —— 凡是你想让大模型读的 PDF,都能转。

---

## 这玩意儿干啥用的(大白话)

你有一堆 PDF,想让 AI 帮你分析。但 AI 不能直接"看"PDF,得先转成纯文字。

市面工具遇到**中文字体有问题的 PDF 会卡死或丢中文**。pdf2md 专门解决这个:**自动判断**该用哪种方法,中文完整保留。

聪明在于"分层兜底":

```
PDF 进来 → 先花 1 秒"体检"
   ├─ 文字层干净   → 快速通道(pymupdf4llm,2-14 秒搞定)
   └─ 扫描件/中文坏 → OCR 通道(ocrmypdf + Tesseract,慢但能救)
```

什么时候自动走 OCR:
- PDF 是扫描件(没有文字层)
- 中文字体的 Unicode 映射坏了(医疗 PDF 常见)
- 整页几乎都是图片

---

## 快速开始

```bash
pdf2md report.pdf
# → 同目录生成 report.md + report.log
```

就这一条命令,95% 的情况够用。

---

## 安装

### Windows(一次性配置)

```powershell
# 在仓库根目录下
.\scripts\install.ps1
```

会装好:
- Python 依赖(进 `.venv/`)
- Tesseract OCR 5.x + `chi_sim` 简体中文语言包
- Ghostscript 10.x(ocrmypdf 需要)

> ⚠️ 国内网络 winget 经常失败。脚本会检测并给出手动下载链接:
> - Tesseract(勾选 Chinese Simplified 即可顺带装中文包):
>   https://digi.bib.uni-mannheim.de/tesseract/tesseract-ocr-w64-setup-5.5.0.20241111.exe
> - Ghostscript(AGPL Windows 64-bit):
>   https://www.ghostscript.com/releases/gsdnld.html

### 只装 Python 部分

```bash
python -m venv .venv
.venv/Scripts/pip install -e .
```

仍需自行把 Tesseract 和 Ghostscript 装到 PATH。

---

## 用法

### 单个文件

```bash
pdf2md report.pdf
pdf2md report.pdf -o out/result.md
pdf2md report.pdf -o out/          # -o 给目录也行,自动写进去
```

### 批量

```bash
pdf2md *.pdf                # 通配符,每个 PDF 出一个 .md
pdf2md *.pdf -o output_dir/ # 所有 markdown 进 output_dir/
```

### 调节选项

| 选项 | 作用 |
|---|---|
| `--force-ocr` | 跳过探测,强制 OCR。更慢但更稳。 |
| `--no-ocr` | 禁止 OCR。探测想用 OCR 时会明确报错。 |
| `--lang chi_sim+eng` | 指定 OCR 语言。默认自动选。 |
| `--dry-run` | 只探测,打印走哪条路,不实际转换。 |
| `-v` / `--verbose` | 打印探测理由。 |
| `-q` / `--quiet` | 只报错。 |

### 退出码

- `0` 成功
- `1` 转换失败(OCR 崩溃等)
- `2` 参数错误(文件不存在、非 PDF)
- `3` PDF 加密

---

## 输出

每份 PDF 产出两个文件:
- `<名字>.md` —— Markdown 正文
- `<名字>.log` —— 一行 JSON,记录用了哪条策略、耗时、探测指标、警告

日志示例:
```json
{"source_pdf": "report.pdf", "output_md": "report.md", "strategy_used": "native",
 "elapsed_seconds": 8.7, "probe": {"strategy": "native", "reason": "text layer looks clean"},
 "warnings": []}
```

---

## 探测器怎么判断走哪条路

扫描前 3 页,然后:

| 条件 | 决定 |
|---|---|
| `< 50 字符/页` | OCR(判定为扫描件) |
| `中文占比 < 5%` 且文档含中文 | OCR(判定中文字体损坏) |
| `图片覆盖 > 80%` | OCR(判定图片页) |
| 其他 | 原生快速通道 |

用 `--force-ocr` / `--no-ocr` 手动覆盖。

---

## 实测性能(i5-8265U / 8GB 笔记本)

| 场景 | 耗时 | 中文 |
|---|---|---|
| 小制度 PDF(几百 KB) | 1-9 秒 | 100% 完整 |
| 17MB 英文论文 | 14.5 秒 | — |

轻量、内存友好,普通笔记本完全够跑。

---

## 项目定位

pdf2md 是一套"制度知识中台"的**底层管道**,上面还有两层(规划中):

```
matrix-skill  —— 制度全景映射矩阵(规划中)
policy-skill  —— 制度 → 结构化知识卡片(规划中)
pdf2md        —— PDF → markdown(本仓库,已可用)  ←
```

---

## 开发

```bash
.venv/Scripts/pip install -e ".[dev]"
.venv/Scripts/pytest
```

测试样本(`tests/fixtures/`)首次运行时自动生成。**不要提交真实用户 PDF。**

当前测试:43 passed + 3 skipped(3 个 skip 是 OCR 测试,装好 Tesseract 后自动启用)。

---

## License

MIT.
