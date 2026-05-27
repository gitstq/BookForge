<p align="center">
  <a href="README.md">简体中文</a> | <a href="README.zh-TW.md">繁體中文</a> | <a href="README.en.md">English</a>
</p>

<h1 align="center">📖 BookForge</h1>

<p align="center">
  <strong>轻量级电子书转有声书智能引擎</strong><br>
  Lightweight Ebook to Audiobook Intelligent Engine
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/GPU-Not_Required-success.svg" alt="Zero GPU">
  <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-informational.svg" alt="Cross Platform">
</p>

---

## 🎉 项目介绍

**BookForge** 是一款轻量级的电子书转有声书智能引擎，**零GPU依赖**，支持将 TXT、EPUB、PDF、Markdown 等格式的电子书转换为高质量有声书。

### 💡 灵感来源

在有声书市场持续增长的背景下，将已有电子书转为有声书是一个真实且高频的需求。现有工具要么依赖重型框架（如Calibre + 大型TTS模型），要么需要GPU支持，门槛较高。BookForge 致力于打造一个**零GPU、零重型依赖、开箱即用**的轻量级解决方案。

### 🌟 自研差异化亮点

- **零GPU依赖**：使用微软 Edge TTS 免费在线服务，无需任何GPU硬件
- **零重型依赖**：不需要安装 Calibre 等大型软件，纯 Python 实现
- **智能章节检测**：自动识别中英文书籍的章节结构，支持 20+ 种章节格式
- **中文深度优化**：自动编码检测（UTF-8/GBK/GB2312/Big5）、中文标点处理
- **断点续传**：转换中断后可从上次位置继续，不浪费已完成的工作
- **双界面**：CLI 命令行 + Web UI 网页界面，满足不同使用场景
- **批量处理**：支持目录级批量转换，一键处理整个书库
- **322+ 语音**：支持 140+ 种语言的 322 个高质量语音

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 📁 **多格式支持** | TXT、EPUB、PDF、Markdown |
| 🎤 **322+ 高质量语音** | 140+ 种语言，微软 Edge TTS 自然语音 |
| 🧠 **智能章节检测** | 自动识别中英文 20+ 种章节格式 |
| ⚡ **语速调节** | 0.5x ~ 2.0x 自由调节 |
| 🎵 **多音频格式** | MP3、WAV、OGG |
| 🔄 **断点续传** | 中断后自动恢复 |
| 📦 **批量处理** | 目录级批量转换 |
| 🌐 **Web UI** | 内置网页界面 |
| 🔌 **离线模式** | 支持本地 TTS 引擎 |
| 🛡️ **隐私优先** | 本地处理，数据不上传 |

---

## 🚀 快速开始

### 环境要求

- **Python** >= 3.8
- **网络连接**（Edge TTS 引擎需要，本地引擎不需要）
- **操作系统**：Windows / macOS / Linux

### 安装

```bash
# 使用 pip 安装（推荐）
pip install bookforge

# 或者从源码安装
git clone https://github.com/gitstq/BookForge.git
cd BookForge
pip install -e .

# 安装可选依赖
pip install bookforge[local]    # 本地离线 TTS 引擎
pip install bookforge[pdf]      # 增强 PDF 解析
pip install bookforge[audio]    # 音频格式转换
pip install bookforge[all]      # 安装所有可选依赖
```

### 基本使用

```bash
# 转换 TXT 为有声书
bookforge convert book.txt

# 指定语音和语速
bookforge convert book.epub --voice zh-CN-YunxiNeural --speed 1.2

# 查看 TTS 语音列表
bookforge voices

# 查看书籍信息
bookforge info book.txt

# 批量转换
bookforge batch ./my_books/ --output ./audiobooks/

# 启动 Web UI
bookforge web --port 8080
```

### 高级用法

```bash
# 使用本地离线 TTS 引擎（无需网络）
bookforge convert book.txt --engine local

# 指定输出格式
bookforge convert book.txt --format wav

# 断点续传
bookforge convert book.epub --resume

# 禁用章节检测（整本书作为一个音频）
bookforge convert book.txt --no-chapters

# 强制指定语言
bookforge convert book.txt --lang zh

# 递归搜索子目录批量转换
bookforge batch ./library/ --recursive --output ./audiobooks/
```

---

## 📖 详细使用指南

### 支持的电子书格式

| 格式 | 扩展名 | 说明 |
|------|--------|------|
| 纯文本 | `.txt` | 支持 UTF-8/GBK/GB2312/Big5 编码自动检测 |
| Markdown | `.md` | 自动去除 Markdown 格式标记 |
| EPUB | `.epub` | 解析 OPF 元数据、Spine 目录结构 |
| PDF | `.pdf` | 基础文本提取（推荐安装 pdfplumber 增强） |

### 智能章节检测

BookForge 内置了强大的章节检测引擎，支持以下格式：

**中文书籍：**
- `第一章 标题`、`第1章 标题`、`第一节 标题`
- `卷一 标题`、`序章`、`楔子`、`引言`、`尾声`、`后记`

**英文书籍：**
- `Chapter 1 Title`、`CHAPTER I Title`
- `Part 1 Title`、`Prologue`、`Epilogue`、`Introduction`

### TTS 语音引擎

| 引擎 | 说明 | 需要网络 | 语音数量 |
|------|------|----------|----------|
| **Edge TTS**（默认） | 微软在线 TTS，高质量自然语音 | ✅ | 322+ |
| **Local TTS** | 系统本地 TTS 引擎 | ❌ | 取决于系统 |

### Web UI 界面

启动 Web UI 后，在浏览器中访问 `http://localhost:8080`，可以：

1. 📁 输入电子书文件路径
2. 📋 预览书籍信息和章节列表
3. 🎤 选择 TTS 语音和语速
4. 🚀 一键开始转换
5. 📊 实时查看转换进度

---

## 💡 设计思路与迭代规划

### 设计理念

BookForge 遵循以下设计原则：

1. **零门槛**：不需要 GPU、不需要 Calibre、不需要大型模型，pip install 即用
2. **智能化**：自动检测编码、语言、章节结构，减少用户配置
3. **可靠性**：断点续传、进度保存、完善的错误处理
4. **可扩展**：插件化架构，支持自定义解析器和 TTS 引擎

### 技术选型

- **Python**：生态成熟、开发效率高、跨平台兼容
- **Edge TTS**：免费、高质量、400+ 语音、无需 API Key
- **pyttsx3**：离线备选方案，使用系统原生 TTS
- **标准库优先**：EPUB 解析使用内置 zipfile + xml.etree，零外部依赖

### 后续迭代计划

- [ ] 🎙️ 语音克隆功能（基于 Coqui TTS）
- [ ] 📱 移动端适配（响应式 Web UI）
- [ ] ☁️ 云端批量处理（Docker 部署）
- [ ] 🔄 音频后处理（降噪、均衡、音量标准化）
- [ ] 📚 在线书库集成（Project Gutenberg、Z-Library）
- [ ] 🎵 背景音乐自动添加
- [ ] 📖 M4B 有声书格式输出（带章节书签）

---

## 📦 打包与部署

### 作为 Python 包使用

```python
from bookforge import BookForgeEngine, ParserFactory, TTSEngineFactory
from bookforge.core.models import ConversionConfig
from pathlib import Path

# 解析电子书
parser = ParserFactory.create_parser(Path("book.txt"))
book_info = parser.parse(Path("book.txt"))

# 配置转换参数
config = ConversionConfig(
    voice="zh-CN-XiaoxiaoNeural",
    speed=1.0,
    engine="edge",
    audio_format="mp3"
)

# 执行转换
engine = BookForgeEngine()
result = engine.convert(
    input_file=Path("book.txt"),
    book_info=book_info,
    config=config
)
print(f"Output: {result.output_path}")
```

### Docker 部署

```dockerfile
FROM python:3.10-slim
RUN pip install bookforge[all]
EXPOSE 8080
CMD ["bookforge", "web", "--host", "0.0.0.0", "--port", "8080"]
```

---

## 🤝 贡献指南

欢迎参与 BookForge 的开发！请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解详情。

### 提交规范

使用 Angular 提交规范：

```
feat: 新增功能
fix: 修复问题
docs: 文档更新
refactor: 代码重构
test: 测试相关
chore: 构建/工具相关
```

### Issue 反馈

提交 Issue 时请包含：
- Python 版本
- 操作系统
- BookForge 版本
- 复现步骤
- 错误信息

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">LobsterBot</a>
</p>
