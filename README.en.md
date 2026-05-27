<p align="center">
  <a href="README.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.en.md">English</a>
</p>

<h1 align="center">📖 BookForge</h1>

<p align="center">
  <strong>Lightweight Ebook to Audiobook Intelligent Engine</strong><br>
  轻量级电子书转有声书智能引擎
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/GPU-Not_Required-success.svg" alt="Zero GPU">
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-informational.svg" alt="Cross Platform">
</p>

---

## 🎉 About

**BookForge** is a lightweight ebook-to-audiobook intelligent engine with **zero GPU dependency**. It converts ebooks in TXT, EPUB, PDF, and Markdown formats into high-quality audiobooks.

### 💡 Inspiration

With the growing audiobook market, converting existing ebooks to audiobooks is a real and frequent need. Existing tools either depend on heavy frameworks (like Calibre + large TTS models) or require GPU support, creating a high barrier to entry. BookForge aims to build a **zero-GPU, zero-heavy-dependency, ready-to-use** lightweight solution.

### 🌟 Key Differentiators

- **Zero GPU Required**: Uses Microsoft Edge TTS free online service — no GPU hardware needed
- **Zero Heavy Dependencies**: No need to install Calibre or other large software — pure Python
- **Smart Chapter Detection**: Automatically identifies chapter structures in 20+ Chinese and English formats
- **Chinese-Optimized**: Auto encoding detection (UTF-8/GBK/GB2312/Big5), Chinese punctuation handling
- **Resume Support**: Continue from where you left off after interruption
- **Dual Interface**: CLI command line + Web UI for different usage scenarios
- **Batch Processing**: Directory-level batch conversion for entire libraries
- **322+ Voices**: High-quality voices in 140+ languages

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📁 **Multi-Format** | TXT, EPUB, PDF, Markdown |
| 🎤 **322+ Voices** | 140+ languages, Microsoft Edge TTS natural voices |
| 🧠 **Smart Chapters** | Auto-detect 20+ chapter format patterns |
| ⚡ **Speed Control** | Adjustable from 0.5x to 2.0x |
| 🎵 **Audio Formats** | MP3, WAV, OGG output |
| 🔄 **Resume Support** | Auto-recover from interruptions |
| 📦 **Batch Mode** | Directory-level batch conversion |
| 🌐 **Web UI** | Built-in web interface |
| 🔌 **Offline Mode** | Local TTS engine support |
| 🛡️ **Privacy First** | Local processing, no data upload |

---

## 🚀 Quick Start

### Requirements

- **Python** >= 3.8
- **Internet connection** (required for Edge TTS; not needed for local engine)
- **OS**: Windows / macOS / Linux

### Installation

```bash
# Install via pip (recommended)
pip install bookforge

# Or install from source
git clone https://github.com/gitstq/BookForge.git
cd BookForge
pip install -e .

# Install optional dependencies
pip install bookforge[local]    # Offline local TTS engine
pip install bookforge[pdf]      # Enhanced PDF parsing
pip install bookforge[audio]    # Audio format conversion
pip install bookforge[all]      # Install all optional dependencies
```

### Basic Usage

```bash
# Convert TXT to audiobook
bookforge convert book.txt

# Specify voice and speed
bookforge convert book.epub --voice zh-CN-YunxiNeural --speed 1.2

# List available TTS voices
bookforge voices

# Show book information
bookforge info book.txt

# Batch convert
bookforge batch ./my_books/ --output ./audiobooks/

# Start Web UI
bookforge web --port 8080
```

### Advanced Usage

```bash
# Use local offline TTS engine (no internet needed)
bookforge convert book.txt --engine local

# Specify output format
bookforge convert book.txt --format wav

# Resume from last progress
bookforge convert book.epub --resume

# Disable chapter detection (entire book as one audio)
bookforge convert book.txt --no-chapters

# Force language
bookforge convert book.txt --lang en

# Recursive batch conversion
bookforge batch ./library/ --recursive --output ./audiobooks/
```

---

## 📖 Detailed Guide

### Supported Ebook Formats

| Format | Extension | Description |
|--------|-----------|-------------|
| Plain Text | `.txt` | Auto-detect UTF-8/GBK/GB2312/Big5 encoding |
| Markdown | `.md` | Auto-strip Markdown formatting |
| EPUB | `.epub` | Parse OPF metadata and Spine structure |
| PDF | `.pdf` | Basic text extraction (install pdfplumber for enhanced support) |

### Smart Chapter Detection

BookForge includes a powerful chapter detection engine supporting:

**Chinese Books:**
- `第一章 Title`, `第1章 Title`, `第一节 Title`
- `卷一 Title`, `序章`, `楔子`, `引言`, `尾声`, `后记`

**English Books:**
- `Chapter 1 Title`, `CHAPTER I Title`
- `Part 1 Title`, `Prologue`, `Epilogue`, `Introduction`

### TTS Engines

| Engine | Description | Internet | Voices |
|--------|-------------|----------|--------|
| **Edge TTS** (default) | Microsoft online TTS, high-quality natural voices | ✅ | 322+ |
| **Local TTS** | System native TTS engine | ❌ | Varies by OS |

### Web UI

After starting the Web UI, visit `http://localhost:8080` in your browser to:

1. 📁 Enter ebook file path
2. 📋 Preview book info and chapter list
3. 🎤 Select TTS voice and speed
4. 🚀 Start conversion with one click
5. 📊 Monitor real-time progress

---

## 💡 Design Philosophy & Roadmap

### Design Principles

1. **Zero Barrier**: No GPU, no Calibre, no large models — just `pip install`
2. **Intelligent**: Auto-detect encoding, language, chapter structure
3. **Reliable**: Resume support, progress saving, robust error handling
4. **Extensible**: Plugin architecture for custom parsers and TTS engines

### Roadmap

- [ ] 🎙️ Voice cloning (based on Coqui TTS)
- [ ] 📱 Mobile-responsive Web UI
- [ ] ☁️ Cloud batch processing (Docker deployment)
- [ ] 🔄 Audio post-processing (noise reduction, normalization)
- [ ] 📚 Online library integration (Project Gutenberg)
- [ ] 🎵 Automatic background music
- [ ] 📖 M4B audiobook format output (with chapter bookmarks)

---

## 📦 Packaging & Deployment

### As a Python Library

```python
from bookforge import BookForgeEngine, ParserFactory
from bookforge.core.models import ConversionConfig
from pathlib import Path

# Parse ebook
parser = ParserFactory.create_parser(Path("book.txt"))
book_info = parser.parse(Path("book.txt"))

# Configure conversion
config = ConversionConfig(
    voice="en-US-JennyNeural",
    speed=1.0,
    engine="edge",
    audio_format="mp3"
)

# Convert
engine = BookForgeEngine()
result = engine.convert(
    input_file=Path("book.txt"),
    book_info=book_info,
    config=config
)
print(f"Output: {result.output_path}")
```

### Docker Deployment

```dockerfile
FROM python:3.10-slim
RUN pip install bookforge[all]
EXPOSE 8080
CMD ["bookforge", "web", "--host", "0.0.0.0", "--port", "8080"]
```

---

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details.

### Commit Convention

Follow the Angular commit convention:

```
feat: new feature
fix: bug fix
docs: documentation update
refactor: code refactoring
test: test related
chore: build/tooling
```

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">LobsterBot</a>
</p>
