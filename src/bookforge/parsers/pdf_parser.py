"""
PDF Parser - Parses PDF files using pure Python (no external dependencies)
"""

import re
from pathlib import Path
from typing import List, Optional

from .base import BaseParser
from ..core.models import BookInfo, Chapter


class PdfParser(BaseParser):
    """
    Parser for PDF files.
    
    Uses a lightweight built-in PDF text extraction approach.
    For best results, install pdfplumber: pip install bookforge[pdf]
    """

    def parse(self, file_path: Path) -> BookInfo:
        """Parse a PDF file."""
        # Try pdfplumber first (best quality)
        try:
            return self._parse_with_pdfplumber(file_path)
        except ImportError:
            pass

        # Fallback to built-in basic PDF text extraction
        try:
            return self._parse_builtin(file_path)
        except Exception as e:
            raise ValueError(f"Failed to parse PDF: {e}. For better PDF support, install: pip install bookforge[pdf]") from e

    def _parse_with_pdfplumber(self, file_path: Path) -> BookInfo:
        """Parse PDF using pdfplumber for high-quality text extraction."""
        import pdfplumber

        full_text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    full_text += text + "\n\n"

        if not full_text.strip():
            raise ValueError("No text content found in PDF (might be scanned/image-based)")

        # Clean up text
        full_text = self._clean_pdf_text(full_text)

        # Detect language
        language = self._detect_language(full_text)

        # Extract title
        title = self._extract_title(full_text, file_path)

        # Detect chapters
        chapters = self._detect_chapters(full_text, language)

        total_words = len(full_text.split())

        return BookInfo(
            title=title,
            author="Unknown",
            language=language,
            chapters=chapters,
            total_words=total_words,
            metadata={
                'file': str(file_path),
                'format': 'pdf',
                'parser': 'pdfplumber'
            }
        )

    def _parse_builtin(self, file_path: Path) -> BookInfo:
        """Basic built-in PDF text extraction (limited quality)."""
        content = file_path.read_bytes()

        # Extract text between stream markers
        text_parts = []
        # Find text strings in PDF
        # This is a simplified extraction - works for basic text PDFs
        pattern = re.compile(
            rb'\(([^)]*)\)\s*Tj|'
            rb'\(([^)]*)\)\s*TJ|'
            rb'BT\s*(.*?)\s*ET',
            re.DOTALL
        )

        for match in pattern.finditer(content):
            for group in match.groups():
                if group:
                    try:
                        text = group.decode('latin-1', errors='replace')
                        # Filter out non-printable characters
                        text = re.sub(r'[^\x20-\x7e\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]', '', text)
                        if text.strip():
                            text_parts.append(text)
                    except Exception:
                        continue

        full_text = '\n'.join(text_parts)
        full_text = self._clean_pdf_text(full_text)

        if not full_text.strip():
            raise ValueError("No text content could be extracted from PDF")

        language = self._detect_language(full_text)
        title = self._extract_title(full_text, file_path)
        chapters = self._detect_chapters(full_text, language)
        total_words = len(full_text.split())

        return BookInfo(
            title=title,
            author="Unknown",
            language=language,
            chapters=chapters,
            total_words=total_words,
            metadata={
                'file': str(file_path),
                'format': 'pdf',
                'parser': 'builtin'
            }
        )

    def _clean_pdf_text(self, text: str) -> str:
        """Clean up extracted PDF text."""
        # Remove excessive whitespace
        text = re.sub(r'[ \t]{3,}', ' ', text)
        # Normalize line endings
        text = re.sub(r'\r\n', '\n', text)
        # Remove page numbers (standalone numbers)
        text = re.sub(r'\n\s*\d{1,4}\s*\n', '\n', text)
        # Clean up multiple blank lines
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()

    def _detect_language(self, text: str) -> str:
        """Detect language of text."""
        sample = text[:5000]
        zh_chars = len(re.findall(r'[\u4e00-\u9fff]', sample))
        total_chars = len(re.findall(r'\w', sample))

        if total_chars == 0:
            return 'unknown'

        zh_ratio = zh_chars / total_chars
        if zh_ratio > 0.3:
            return 'zh'
        elif zh_ratio < 0.05:
            return 'en'
        return 'mixed'

    def _extract_title(self, text: str, file_path: Path) -> str:
        """Extract title from text or filename."""
        lines = [l.strip() for l in text.split('\n') if l.strip()]
        if lines:
            title = lines[0]
            if 2 < len(title) < 100:
                return title
        return file_path.stem.replace('_', ' ').replace('-', ' ')

    def _detect_chapters(self, text: str, language: str) -> List[Chapter]:
        """Detect chapters in text."""
        from .txt_parser import TxtParser
        txt_parser = TxtParser()
        return txt_parser._detect_chapters(text, language)

    def supported_extensions(self) -> list:
        return ['.pdf']
