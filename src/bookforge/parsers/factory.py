"""
Parser Factory - Creates appropriate parser based on file type
"""

from pathlib import Path
from typing import Optional
from ..core.models import BookInfo


class ParserFactory:
    """Factory for creating ebook parsers."""

    _parsers = {}

    @classmethod
    def register(cls, extension: str, parser_class):
        """Register a parser for a file extension."""
        cls._parsers[extension.lower()] = parser_class

    @classmethod
    def create_parser(cls, file_path: Path):
        """
        Create appropriate parser for the given file.

        Args:
            file_path: Path to the ebook file

        Returns:
            Parser instance

        Raises:
            ValueError: If file format is not supported
        """
        ext = file_path.suffix.lower()

        if ext in cls._parsers:
            return cls._parsers[ext]()

        # Auto-discover and register built-in parsers
        cls._discover_parsers()

        if ext in cls._parsers:
            return cls._parsers[ext]()

        raise ValueError(
            f"Unsupported file format: {ext}\n"
            f"Supported formats: {', '.join(sorted(cls._parsers.keys()))}"
        )

    @classmethod
    def _discover_parsers(cls):
        """Discover and register built-in parsers."""
        if cls._parsers:
            return

        try:
            from .txt_parser import TxtParser
            cls.register('.txt', TxtParser)
            cls.register('.md', TxtParser)
        except ImportError:
            pass

        try:
            from .epub_parser import EpubParser
            cls.register('.epub', EpubParser)
        except ImportError:
            pass

        try:
            from .pdf_parser import PdfParser
            cls.register('.pdf', PdfParser)
        except ImportError:
            pass

    @classmethod
    def supported_formats(cls) -> list:
        """Get list of supported file formats."""
        cls._discover_parsers()
        return sorted(cls._parsers.keys())
