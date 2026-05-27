"""Tests for BookForge parsers."""

import os
import tempfile
import pytest
from pathlib import Path

# Add src to path
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bookforge.parsers.factory import ParserFactory
from bookforge.parsers.txt_parser import TxtParser
from bookforge.core.models import Chapter


class TestTxtParser:
    """Test cases for TXT parser."""

    def setup_method(self):
        self.parser = TxtParser()

    def test_parse_simple_text(self):
        """Test parsing a simple text file."""
        content = "My Book Title\n\nThis is the first paragraph.\n\nThis is the second paragraph."
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            result = self.parser.parse(Path(f.name))

        assert result.title == "My Book Title"
        assert result.total_words > 0
        assert len(result.chapters) >= 1
        os.unlink(f.name)

    def test_parse_chinese_text(self):
        """Test parsing Chinese text."""
        content = "测试书籍\n\n这是第一段内容。\n\n这是第二段内容。"
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            result = self.parser.parse(Path(f.name))

        assert result.language == 'zh'
        assert result.total_words > 0
        os.unlink(f.name)

    def test_chapter_detection_chinese(self):
        """Test Chinese chapter detection."""
        content = """第一章 开始

这是第一章的内容。
有很多文字在这里。

第二章 发展

这是第二章的内容。
故事继续发展。

第三章 结局

这是最后一章。"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            result = self.parser.parse(Path(f.name))

        assert len(result.chapters) >= 3
        os.unlink(f.name)

    def test_chapter_detection_english(self):
        """Test English chapter detection."""
        content = """Book Title

Chapter 1 The Beginning

This is the first chapter content.

Chapter 2 The Middle

This is the second chapter content."""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            result = self.parser.parse(Path(f.name))

        assert len(result.chapters) >= 2
        os.unlink(f.name)

    def test_markdown_stripping(self):
        """Test markdown formatting removal."""
        content = """# Book Title

## Chapter 1

This has **bold** and *italic* text.

- List item 1
- List item 2

[Link text](https://example.com)
"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            result = self.parser.parse(Path(f.name))

        assert '**' not in result.chapters[0].content if result.chapters else True
        os.unlink(f.name)

    def test_encoding_detection(self):
        """Test file encoding detection."""
        content = "测试中文内容"
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='gbk') as f:
            f.write(content)
            f.flush()
            result = self.parser.parse(Path(f.name))

        assert result.language == 'zh'
        os.unlink(f.name)

    def test_empty_file(self):
        """Test handling of empty file."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write("")
            f.flush()
            result = self.parser.parse(Path(f.name))

        assert result.total_words == 0
        os.unlink(f.name)

    def test_author_extraction(self):
        """Test author extraction from text."""
        content = """Book Title
作者：张三

Some content here."""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            result = self.parser.parse(Path(f.name))

        assert result.author == "张三"
        os.unlink(f.name)


class TestParserFactory:
    """Test cases for ParserFactory."""

    def test_create_txt_parser(self):
        """Test creating TXT parser."""
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as f:
            f.write(b"test")
            f.flush()
            parser = ParserFactory.create_parser(Path(f.name))
            assert isinstance(parser, TxtParser)
            os.unlink(f.name)

    def test_create_md_parser(self):
        """Test creating MD parser."""
        with tempfile.NamedTemporaryFile(suffix='.md', delete=False) as f:
            f.write(b"test")
            f.flush()
            parser = ParserFactory.create_parser(Path(f.name))
            assert isinstance(parser, TxtParser)
            os.unlink(f.name)

    def test_unsupported_format(self):
        """Test error on unsupported format."""
        with tempfile.NamedTemporaryFile(suffix='.xyz', delete=False) as f:
            f.write(b"test")
            f.flush()
            with pytest.raises(ValueError):
                ParserFactory.create_parser(Path(f.name))
            os.unlink(f.name)

    def test_supported_formats(self):
        """Test listing supported formats."""
        formats = ParserFactory.supported_formats()
        assert '.txt' in formats
        assert '.md' in formats


class TestChapterSplitting:
    """Test chapter splitting logic."""

    def setup_method(self):
        self.parser = TxtParser()

    def test_split_by_size(self):
        """Test splitting content by size."""
        long_text = "Word " * 10000
        chapters = self.parser._split_by_size(long_text, target_size=100)
        assert len(chapters) >= 1

    def test_split_sentences_in_engine(self):
        """Test sentence splitting in engine."""
        from bookforge.core.engine import BookForgeEngine
        engine = BookForgeEngine()
        long_sentence = "This is a very long sentence. " * 100
        result = engine._split_sentences(long_sentence, max_length=200)
        assert len(result) >= 1
