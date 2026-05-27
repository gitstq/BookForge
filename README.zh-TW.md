<p align="center">
  <a href="README.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.en.md">English</a>
</p>

<h1 align="center">📖 BookForge</h1>

<p align="center">
  <strong>輕量級電子書轉有聲書智慧引擎</strong><br>
  Lightweight Ebook to Audiobook Intelligent Engine
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/GPU-Not_Required-success.svg" alt="Zero GPU">
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-informational.svg" alt="Cross Platform">
</p>

---

## 🎉 專案介紹

**BookForge** 是一款輕量級的電子書轉有聲書智慧引擎，**零GPU依賴**，支援將 TXT、EPUB、PDF、Markdown 等格式的電子書轉換為高品質有聲書。

### 💡 靈感來源

在有聲書市場持續增長的背景下，將已有電子書轉為有聲書是一個真實且高頻的需求。現有工具要麼依賴重型框架（如 Calibre + 大型 TTS 模型），要麼需要 GPU 支援，門檻較高。BookForge 致力於打造一個**零 GPU、零重型依賴、開箱即用**的輕量級解決方案。

### 🌟 自研差異化亮點

- **零 GPU 依賴**：使用微軟 Edge TTS 免費線上服務，無需任何 GPU 硬體
- **零重型依賴**：不需要安裝 Calibre 等大型軟體，純 Python 實現
- **智慧章節偵測**：自動識別中英文書籍的章節結構，支援 20+ 種章節格式
- **中文深度最佳化**：自動編碼偵測（UTF-8/GBK/GB2312/Big5）、中文標點處理
- **斷點續傳**：轉換中斷後可從上次位置繼續，不浪費已完成的工作
- **雙介面**：CLI 命令列 + Web UI 網頁介面，滿足不同使用場景
- **批次處理**：支援目錄級批次轉換，一鍵處理整個書庫
- **322+ 語音**：支援 140+ 種語言的 322 個高品質語音

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 📁 **多格式支援** | TXT、EPUB、PDF、Markdown |
| 🎤 **322+ 高品質語音** | 140+ 種語言，微軟 Edge TTS 自然語音 |
| 🧠 **智慧章節偵測** | 自動識別中英文 20+ 種章節格式 |
| ⚡ **語速調節** | 0.5x ~ 2.0x 自由調節 |
| 🎵 **多音訊格式** | MP3、WAV、OGG |
| 🔄 **斷點續傳** | 中斷後自動恢復 |
| 📦 **批次處理** | 目錄級批次轉換 |
| 🌐 **Web UI** | 內建網頁介面 |
| 🔌 **離線模式** | 支援本地 TTS 引擎 |
| 🛡️ **隱私優先** | 本地處理，資料不上傳 |

---

## 🚀 快速開始

### 環境要求

- **Python** >= 3.8
- **網路連線**（Edge TTS 引擎需要，本地引擎不需要）
- **作業系統**：Windows / macOS / Linux

### 安裝

```bash
# 使用 pip 安裝（推薦）
pip install bookforge

# 或從原始碼安裝
git clone https://github.com/gitstq/BookForge.git
cd BookForge
pip install -e .

# 安裝可選依賴
pip install bookforge[local]    # 本地離線 TTS 引擎
pip install bookforge[pdf]      # 增強 PDF 解析
pip install bookforge[audio]    # 音訊格式轉換
pip install bookforge[all]      # 安裝所有可選依賴
```

### 基本使用

```bash
# 轉換 TXT 為有聲書
bookforge convert book.txt

# 指定語音和語速
bookforge convert book.epub --voice zh-CN-YunxiNeural --speed 1.2

# 查看 TTS 語音列表
bookforge voices

# 查看書籍資訊
bookforge info book.txt

# 批次轉換
bookforge batch ./my_books/ --output ./audiobooks/

# 啟動 Web UI
bookforge web --port 8080
```

### 進階用法

```bash
# 使用本地離線 TTS 引擎（無需網路）
bookforge convert book.txt --engine local

# 指定輸出格式
bookforge convert book.txt --format wav

# 斷點續傳
bookforge convert book.epub --resume

# 停用章節偵測（整本書作為一個音訊）
bookforge convert book.txt --no-chapters

# 強制指定語言
bookforge convert book.txt --lang zh

# 遞迴搜尋子目錄批次轉換
bookforge batch ./library/ --recursive --output ./audiobooks/
```

---

## 📖 詳細使用指南

### 支援的電子書格式

| 格式 | 副檔名 | 說明 |
|------|--------|------|
| 純文字 | `.txt` | 支援 UTF-8/GBK/GB2312/Big5 編碼自動偵測 |
| Markdown | `.md` | 自動去除 Markdown 格式標記 |
| EPUB | `.epub` | 解析 OPF 元資料、Spine 目錄結構 |
| PDF | `.pdf` | 基礎文字擷取（推薦安裝 pdfplumber 增強） |

### 智慧章節偵測

BookForge 內建了強大的章節偵測引擎，支援以下格式：

**中文書籍：**
- `第一章 標題`、`第1章 標題`、`第一節 標題`
- `卷一 標題`、`序章`、`楔子`、`引言`、`尾聲`、`後記`

**英文書籍：**
- `Chapter 1 Title`、`CHAPTER I Title`
- `Part 1 Title`、`Prologue`、`Epilogue`、`Introduction`

### TTS 語音引擎

| 引擎 | 說明 | 需要網路 | 語音數量 |
|------|------|----------|----------|
| **Edge TTS**（預設） | 微軟線上 TTS，高品質自然語音 | ✅ | 322+ |
| **Local TTS** | 系統本地 TTS 引擎 | ❌ | 取決於系統 |

---

## 💡 設計思路與迭代規劃

### 設計理念

BookForge 遵循以下設計原則：

1. **零門檻**：不需要 GPU、不需要 Calibre、不需要大型模型，pip install 即用
2. **智慧化**：自動偵測編碼、語言、章節結構，減少使用者配置
3. **可靠性**：斷點續傳、進度儲存、完善的錯誤處理
4. **可擴展**：外掛化架構，支援自訂解析器和 TTS 引擎

### 後續迭代計畫

- [ ] 🎙️ 語音複製功能（基於 Coqui TTS）
- [ ] 📱 行動端適配（響應式 Web UI）
- [ ] ☁️ 雲端批次處理（Docker 部署）
- [ ] 🔄 音訊後處理（降噪、均衡、音量標準化）
- [ ] 📚 線上書庫整合（Project Gutenberg）
- [ ] 🎵 背景音樂自動新增
- [ ] 📖 M4B 有聲書格式輸出（帶章節書籤）

---

## 📦 打包與部署

### 作為 Python 套件使用

```python
from bookforge import BookForgeEngine, ParserFactory
from bookforge.core.models import ConversionConfig
from pathlib import Path

# 解析電子書
parser = ParserFactory.create_parser(Path("book.txt"))
book_info = parser.parse(Path("book.txt"))

# 配置轉換參數
config = ConversionConfig(
    voice="zh-CN-XiaoxiaoNeural",
    speed=1.0,
    engine="edge",
    audio_format="mp3"
)

# 執行轉換
engine = BookForgeEngine()
result = engine.convert(
    input_file=Path("book.txt"),
    book_info=book_info,
    config=config
)
print(f"Output: {result.output_path}")
```

---

## 🤝 貢獻指南

歡迎參與 BookForge 的開發！請閱讀 [CONTRIBUTING.md](CONTRIBUTING.md) 了解詳情。

---

## 📄 開源協議

本專案基於 [MIT License](LICENSE) 開源。

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">LobsterBot</a>
</p>
