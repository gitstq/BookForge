"""Tests for BookForge core engine and models."""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bookforge.core.models import BookInfo, Chapter, ConversionConfig, ConversionProgress, ConversionResult


class TestModels:
    """Test data models."""

    def test_chapter_creation(self):
        """Test Chapter model."""
        chapter = Chapter(
            index=0,
            title="Test Chapter",
            content="Test content here."
        )
        assert chapter.index == 0
        assert chapter.title == "Test Chapter"
        assert chapter.content == "Test content here."

    def test_book_info_creation(self):
        """Test BookInfo model."""
        chapters = [
            Chapter(index=0, title="Chapter 1", content="Content 1"),
            Chapter(index=1, title="Chapter 2", content="Content 2"),
        ]
        info = BookInfo(
            title="Test Book",
            author="Test Author",
            language="en",
            chapters=chapters,
            total_words=100
        )
        assert info.title == "Test Book"
        assert len(info.chapters) == 2
        assert info.total_words == 100

    def test_book_info_full_text(self):
        """Test BookInfo full_text property."""
        chapters = [
            Chapter(index=0, title="Ch1", content="Hello world"),
            Chapter(index=1, title="Ch2", content="Foo bar"),
        ]
        info = BookInfo(chapters=chapters)
        full = info.full_text
        assert "Hello world" in full
        assert "Foo bar" in full

    def test_conversion_config_defaults(self):
        """Test ConversionConfig default values."""
        config = ConversionConfig()
        assert config.voice is None
        assert config.speed == 1.0
        assert config.engine == "edge"
        assert config.audio_format == "mp3"
        assert config.detect_chapters is True

    def test_conversion_progress(self):
        """Test ConversionProgress model."""
        progress = ConversionProgress(
            current=5,
            total=10,
            message="Converting..."
        )
        assert progress.current == 5
        assert progress.total == 10

    def test_conversion_result(self):
        """Test ConversionResult model."""
        result = ConversionResult(
            success=True,
            output_path="/tmp/output",
            total_files=5,
            total_size=1024000
        )
        assert result.success is True
        assert result.total_files == 5


class TestEngineHelpers:
    """Test engine helper methods."""

    def test_split_paragraphs(self):
        """Test paragraph splitting."""
        from bookforge.core.engine import BookForgeEngine
        engine = BookForgeEngine()

        text = "First paragraph.\n\nSecond paragraph.\n\nThird paragraph."
        result = engine._split_paragraphs(text)
        assert len(result) == 3
        assert result[0] == "First paragraph."

    def test_split_long_paragraph(self):
        """Test splitting long paragraphs."""
        from bookforge.core.engine import BookForgeEngine
        engine = BookForgeEngine()

        long_text = "Word " * 500 + ".\n\n" + "Word " * 500 + "."
        result = engine._split_paragraphs(long_text, max_length=500)
        assert len(result) >= 2

    def test_sanitize_filename(self):
        """Test filename sanitization."""
        from bookforge.core.engine import BookForgeEngine
        engine = BookForgeEngine()

        assert engine._sanitize_filename('My Book: A Story') == 'My_Book_A_Story'
        assert engine._sanitize_filename('Test/File\\Name') == 'TestFileName'
        assert engine._sanitize_filename('') == 'Untitled'

    def test_empty_text_handling(self):
        """Test handling of empty text."""
        from bookforge.core.engine import BookForgeEngine
        engine = BookForgeEngine()

        result = engine._split_paragraphs("")
        assert result == []

        result = engine._split_paragraphs(None)
        assert result == []
