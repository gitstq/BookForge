"""Tests for BookForge CLI."""

import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bookforge.cli import CLIHandler


class TestCLIHandler:
    """Test CLI handler methods."""

    def setup_method(self):
        self.handler = CLIHandler()

    def test_format_time(self):
        """Test time formatting."""
        assert CLIHandler._format_time(30) == "30s"
        assert CLIHandler._format_time(90) == "1m 30s"
        assert CLIHandler._format_time(3700) == "1h 1m"

    def test_format_size(self):
        """Test size formatting."""
        assert "B" in CLIHandler._format_size(100)
        assert "KB" in CLIHandler._format_size(2048)
        assert "MB" in CLIHandler._format_size(1048576)
        assert "GB" in CLIHandler._format_size(1073741824)

    def test_show_info_txt(self):
        """Test showing info for TXT file."""
        content = """我的测试书籍
作者：测试作者

第一章 开始

这是第一章的内容，包含一些文字。

第二章 结束

这是第二章的内容。"""

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False, encoding='utf-8') as f:
            f.write(content)
            f.flush()
            # Should not raise
            self.handler.show_info(f.name)
            os.unlink(f.name)

    def test_show_info_nonexistent(self):
        """Test showing info for nonexistent file."""
        try:
            self.handler.show_info("/nonexistent/file.txt")
            assert False, "Should have raised"
        except SystemExit:
            pass
