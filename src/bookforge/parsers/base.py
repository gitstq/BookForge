"""
Base Parser - Abstract base class for ebook parsers
"""

from abc import ABC, abstractmethod
from pathlib import Path
from ..core.models import BookInfo


class BaseParser(ABC):
    """Abstract base class for ebook parsers."""

    @abstractmethod
    def parse(self, file_path: Path) -> BookInfo:
        """
        Parse an ebook file and extract book information.

        Args:
            file_path: Path to the ebook file

        Returns:
            BookInfo with extracted data
        """
        pass

    @abstractmethod
    def supported_extensions(self) -> list:
        """Return list of supported file extensions."""
        pass
