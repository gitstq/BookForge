"""
EPUB Parser - Parses EPUB ebook files
"""

import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from typing import List, Optional
from html import unescape

from .base import BaseParser
from ..core.models import BookInfo, Chapter


class EpubParser(BaseParser):
    """Parser for EPUB ebook files."""

    # XML namespaces used in EPUB
    NAMESPACES = {
        'n': 'urn:oasis:names:tc:opendocument:xmlns:container',
        'opf': 'http://www.idpf.org/2007/opf',
        'dc': 'http://purl.org/dc/elements/1.1/',
        'dcterms': 'http://purl.org/dc/terms/',
        'xhtml': 'http://www.w3.org/1999/xhtml',
        'epub': 'http://www.idpf.org/2007/ops',
    }

    def parse(self, file_path: Path) -> BookInfo:
        """Parse an EPUB file."""
        if not zipfile.is_zipfile(file_path):
            raise ValueError(f"Not a valid EPUB file: {file_path}")

        with zipfile.ZipFile(file_path, 'r') as zf:
            # Read container.xml to find content.opf
            container_path = self._find_content_opf(zf)
            if not container_path:
                raise ValueError("Cannot find content.opf in EPUB")

            # Parse OPF metadata
            title, author, language, spine = self._parse_opf(zf, container_path)

            # Read and parse all spine items
            chapters = self._parse_spine(zf, spine)

        total_words = sum(len(ch.content.split()) for ch in chapters if ch.content)

        return BookInfo(
            title=title,
            author=author,
            language=language,
            chapters=chapters,
            total_words=total_words,
            metadata={
                'file': str(file_path),
                'format': 'epub',
                'spine_items': len(spine)
            }
        )

    def _find_content_opf(self, zf: zipfile.ZipFile) -> Optional[str]:
        """Find the path to content.opf from container.xml."""
        try:
            with zf.open('META-INF/container.xml') as f:
                tree = ET.parse(f)
                root = tree.getroot()
                rootfile = root.find('.//n:rootfile', self.NAMESPACES)
                if rootfile is not None:
                    return rootfile.get('full-path')
        except (KeyError, ET.ParseError):
            pass

        # Fallback: search for .opf files
        for name in zf.namelist():
            if name.endswith('.opf'):
                return name

        return None

    def _parse_opf(self, zf: zipfile.ZipFile, opf_path: str):
        """Parse OPF file for metadata and spine."""
        with zf.open(opf_path) as f:
            tree = ET.parse(f)
            root = tree.getroot()

        # Extract metadata
        title = "Unknown"
        author = "Unknown"
        language = "unknown"

        title_elem = root.find('.//dc:title', self.NAMESPACES)
        if title_elem is not None and title_elem.text:
            title = title_elem.text.strip()

        creator_elem = root.find('.//dc:creator', self.NAMESPACES)
        if creator_elem is not None and creator_elem.text:
            author = creator_elem.text.strip()

        lang_elem = root.find('.//dc:language', self.NAMESPACES)
        if lang_elem is not None and lang_elem.text:
            language = lang_elem.text.strip()

        # Extract spine order
        spine = []
        spine_elem = root.find('.//opf:spine', self.NAMESPACES)
        if spine_elem is not None:
            for itemref in spine_elem.findall('opf:itemref', self.NAMESPACES):
                idref = itemref.get('idref')
                if idref:
                    spine.append(idref)

        # Map idref to href
        manifest = {}
        manifest_elem = root.find('.//opf:manifest', self.NAMESPACES)
        if manifest_elem is not None:
            for item in manifest_elem.findall('opf:item', self.NAMESPACES):
                item_id = item.get('id')
                href = item.get('href')
                media_type = item.get('media-type', '')
                if item_id and href:
                    manifest[item_id] = {
                        'href': href,
                        'media_type': media_type
                    }

        # Resolve spine to file paths
        opf_dir = str(Path(opf_path).parent)
        resolved_spine = []
        for idref in spine:
            if idref in manifest:
                href = manifest[idref]['href']
                if opf_dir:
                    full_path = f"{opf_dir}/{href}"
                else:
                    full_path = href
                # Normalize path
                full_path = full_path.replace('\\', '/')
                # Remove leading ./
                if full_path.startswith('./'):
                    full_path = full_path[2:]
                resolved_spine.append(full_path)

        return title, author, language, resolved_spine

    def _parse_spine(self, zf: zipfile.ZipFile, spine: List[str]) -> List[Chapter]:
        """Parse spine items into chapters."""
        chapters = []

        for idx, file_path in enumerate(spine):
            try:
                if file_path not in zf.namelist():
                    continue

                with zf.open(file_path) as f:
                    content = f.read().decode('utf-8', errors='replace')

                # Extract text from HTML/XHTML
                text = self._html_to_text(content)
                text = text.strip()

                if not text:
                    continue

                # Try to extract chapter title
                title = self._extract_chapter_title(content) or f"Chapter {idx + 1}"

                chapters.append(Chapter(
                    index=len(chapters),
                    title=title,
                    content=text
                ))

            except Exception:
                continue

        return chapters

    def _html_to_text(self, html: str) -> str:
        """Convert HTML content to plain text."""
        # Remove script and style elements
        text = re.sub(r'<script[^>]*>[\s\S]*?</script>', '', html, flags=re.IGNORECASE)
        text = re.sub(r'<style[^>]*>[\s\S]*?</style>', '', text, flags=re.IGNORECASE)

        # Replace common block elements with newlines
        text = re.sub(r'<br\s*/?>', '\n', text, flags=re.IGNORECASE)
        text = re.sub(r'</(p|div|h[1-6]|li|tr|blockquote)>', '\n', text, flags=re.IGNORECASE)
        text = re.sub(r'<(p|div|h[1-6]|li|tr|blockquote)[^>]*>', '\n', text, flags=re.IGNORECASE)

        # Remove all remaining HTML tags
        text = re.sub(r'<[^>]+>', '', text)

        # Decode HTML entities
        text = unescape(text)

        # Clean up whitespace
        text = re.sub(r'[ \t]+', ' ', text)
        text = re.sub(r'\n{3,}', '\n\n', text)

        return text.strip()

    def _extract_chapter_title(self, html: str) -> Optional[str]:
        """Try to extract chapter title from HTML."""
        # Look for h1, h2, h3 tags
        for tag in ['h1', 'h2', 'h3']:
            match = re.search(rf'<{tag}[^>]*>(.*?)</{tag}>', html, flags=re.IGNORECASE | re.DOTALL)
            if match:
                title = self._html_to_text(match.group(1)).strip()
                if title and len(title) < 200:
                    return title

        # Look for title tag
        match = re.search(r'<title[^>]*>(.*?)</title>', html, flags=re.IGNORECASE | re.DOTALL)
        if match:
            title = self._html_to_text(match.group(1)).strip()
            if title and len(title) < 200:
                return title

        return None

    def supported_extensions(self) -> list:
        return ['.epub']
