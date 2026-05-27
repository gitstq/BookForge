"""
BookForge Core - Data models
"""

from dataclasses import dataclass, field
from typing import Optional, List
from pathlib import Path


@dataclass
class Chapter:
    """Represents a single chapter in a book."""
    index: int = 0
    title: str = ""
    content: str = ""
    start_position: int = 0
    end_position: int = 0


@dataclass
class BookInfo:
    """Represents parsed book information."""
    title: str = "Unknown"
    author: str = "Unknown"
    language: str = "auto"
    chapters: List[Chapter] = field(default_factory=list)
    total_words: int = 0
    metadata: dict = field(default_factory=dict)

    @property
    def full_text(self) -> str:
        """Get the full text of the book."""
        return "\n\n".join(ch.content for ch in self.chapters if ch.content)


@dataclass
class ConversionConfig:
    """Configuration for audiobook conversion."""
    voice: Optional[str] = None
    speed: float = 1.0
    engine: str = "edge"
    audio_format: str = "mp3"
    detect_chapters: bool = True
    language: Optional[str] = None
    output_dir: str = "."
    resume: bool = False
    max_paragraph_length: int = 2000
    pause_between_paragraphs: int = 500  # ms
    pause_between_chapters: int = 1500  # ms


@dataclass
class ConversionProgress:
    """Progress tracking for conversion."""
    current: int = 0
    total: int = 0
    message: str = ""
    chapter_title: str = ""
    percentage: float = 0.0


@dataclass
class ConversionResult:
    """Result of a conversion operation."""
    success: bool = True
    output_path: str = ""
    total_files: int = 0
    total_size: int = 0
    duration_seconds: float = 0.0
    error: Optional[str] = None
    chapters_processed: int = 0
