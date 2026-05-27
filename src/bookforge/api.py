"""
BookForge - Lightweight Ebook to Audiobook Intelligent Engine
轻量级电子书转有声书智能引擎

Zero GPU dependency, supports TXT/EPUB/PDF, chapter detection,
multiple TTS engines, batch processing, CLI + Web UI.
"""

from .core.models import BookInfo, Chapter, ConversionConfig, ConversionProgress, ConversionResult
from .core.engine import BookForgeEngine
from .parsers.factory import ParserFactory
from .tts_engines.factory import TTSEngineFactory

__version__ = "1.0.0"
__all__ = [
    'BookInfo', 'Chapter', 'ConversionConfig', 'ConversionProgress',
    'ConversionResult', 'BookForgeEngine', 'ParserFactory', 'TTSEngineFactory'
]
