# Contributing to BookForge 📖

Thank you for your interest in contributing to BookForge! This document provides guidelines for contributing.

## Development Setup

1. Fork the repository
2. Clone your fork: `git clone https://github.com/your-username/BookForge.git`
3. Install in development mode: `pip install -e ".[dev]"`
4. Run tests: `pytest`

## Code Style

- Follow PEP 8 guidelines
- Use Black for formatting: `black src/`
- Maximum line length: 100 characters
- Add docstrings to all public functions and classes

## Pull Request Process

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Make your changes and add tests
3. Run tests: `pytest`
4. Commit with conventional commits: `feat: add new feature` / `fix: bug fix`
5. Push and create a Pull Request

## Issue Reporting

When reporting issues, please include:
- Python version
- Operating system
- BookForge version
- Steps to reproduce
- Error messages or logs

## Project Structure

```
bookforge/
├── src/bookforge/
│   ├── __init__.py          # Package init
│   ├── __main__.py          # CLI entry point
│   ├── cli.py               # CLI handler
│   ├── api.py               # Public API
│   ├── core/
│   │   ├── models.py        # Data models
│   │   └── engine.py        # Main engine
│   ├── parsers/
│   │   ├── factory.py       # Parser factory
│   │   ├── base.py          # Base parser
│   │   ├── txt_parser.py    # TXT/MD parser
│   │   ├── epub_parser.py   # EPUB parser
│   │   └── pdf_parser.py    # PDF parser
│   ├── tts_engines/
│   │   ├── factory.py       # TTS factory
│   │   ├── base.py          # Base TTS engine
│   │   ├── edge_tts.py      # Edge TTS engine
│   │   └── local_tts.py     # Local TTS engine
│   └── web/
│       └── server.py        # Web UI server
└── tests/
```

Thank you for your contributions! 🎉
