"""
TXT/MD Parser - Parses plain text and markdown files
"""

import re
from pathlib import Path
from typing import List, Optional

from .base import BaseParser
from ..core.models import BookInfo, Chapter


class TxtParser(BaseParser):
    """Parser for plain text (.txt) and markdown (.md) files."""

    # Common chapter patterns for Chinese books
    ZH_CHAPTER_PATTERNS = [
        r'^第[一二三四五六七八九十百千万零\d]+[章节回卷篇集部]\s*[：:．.]?\s*(.*)$',
        r'^Chapter\s+\d+[：:.\s]*(.*)$',
        r'^CHAPTER\s+[IVXLCDM\d]+[：:.\s]*(.*)$',
        r'^卷[一二三四五六七八九十百千万零\d]+\s*[：:．.]?\s*(.*)$',
        r'^序[章言篇]\s*[：:．.]?\s*(.*)$',
        r'^楔子\s*[：:．.]?\s*(.*)$',
        r'^引[言子]\s*[：:．.]?\s*(.*)$',
        r'^尾声\s*[：:．.]?\s*(.*)$',
        r'^后记\s*[：:．.]?\s*(.*)$',
        r'^前[言语记]\s*[：:．.]?\s*(.*)$',
        r'^附[录记]\s*[：:．.]?\s*(.*)$',
        r'^目\s*录\s*$',
        r'^【第[一二三四五六七八九十百千万零\d]+[章节回]】\s*(.*)$',
    ]

    # English chapter patterns
    EN_CHAPTER_PATTERNS = [
        r'^Chapter\s+(\d+)[：:.\s]*(.*)$',
        r'^CHAPTER\s+([IVXLCDM]+|\d+)[：:.\s]*(.*)$',
        r'^Part\s+(\d+)[：:.\s]*(.*)$',
        r'^PART\s+([IVXLCDM]+|\d+)[：:.\s]*(.*)$',
        r'^Prologue[：:.\s]*(.*)$',
        r'^Epilogue[：:.\s]*(.*)$',
        r'^Introduction[：:.\s]*(.*)$',
        r'^Conclusion[：:.\s]*(.*)$',
        r'^Foreword[：:.\s]*(.*)$',
        r'^Preface[：:.\s]*(.*)$',
    ]

    def parse(self, file_path: Path) -> BookInfo:
        """Parse a text/markdown file."""
        # Read file content
        try:
            content = file_path.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            # Try common Chinese encodings
            for encoding in ('gbk', 'gb2312', 'gb18030', 'big5', 'utf-16'):
                try:
                    content = file_path.read_text(encoding=encoding)
                    break
                except (UnicodeDecodeError, LookupError):
                    continue
            else:
                raise ValueError(f"Cannot decode file: {file_path}")

        # Remove markdown formatting
        content = self._strip_markdown(content)

        # Detect language
        language = self._detect_language(content)

        # Extract title from first line or filename
        title = self._extract_title(content, file_path)

        # Extract author if present
        author = self._extract_author(content)

        # Detect chapters
        chapters = self._detect_chapters(content, language)

        # Calculate total words
        total_words = len(content.split())

        return BookInfo(
            title=title,
            author=author,
            language=language,
            chapters=chapters,
            total_words=total_words,
            metadata={
                'file': str(file_path),
                'format': file_path.suffix.lower(),
                'encoding': 'utf-8'
            }
        )

    def _strip_markdown(self, content: str) -> str:
        """Remove markdown formatting from content."""
        # Remove headers (# ## ### etc.)
        content = re.sub(r'^#{1,6}\s+', '', content, flags=re.MULTILINE)
        # Remove bold/italic
        content = re.sub(r'\*{1,3}([^*]+)\*{1,3}', r'\1', content)
        # Remove links
        content = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', content)
        # Remove images
        content = re.sub(r'!\[([^\]]*)\]\([^)]+\)', '', content)
        # Remove code blocks
        content = re.sub(r'```[\s\S]*?```', '', content)
        # Remove inline code
        content = re.sub(r'`([^`]+)`', r'\1', content)
        # Remove blockquotes
        content = re.sub(r'^>\s+', '', content, flags=re.MULTILINE)
        # Remove horizontal rules
        content = re.sub(r'^---+$', '', content, flags=re.MULTILINE)
        # Remove list markers
        content = re.sub(r'^[\s]*[-*+]\s+', '', content, flags=re.MULTILINE)
        content = re.sub(r'^[\s]*\d+[.)]\s+', '', content, flags=re.MULTILINE)
        return content

    def _detect_language(self, content: str) -> str:
        """Detect the primary language of the content."""
        sample = content[:5000]
        zh_chars = len(re.findall(r'[\u4e00-\u9fff]', sample))
        total_chars = len(re.findall(r'\w', sample))

        if total_chars == 0:
            return 'unknown'

        zh_ratio = zh_chars / total_chars
        if zh_ratio > 0.3:
            return 'zh'
        elif zh_ratio < 0.05:
            return 'en'
        else:
            return 'mixed'

    def _extract_title(self, content: str, file_path: Path) -> str:
        """Extract book title from content or filename."""
        lines = [l.strip() for l in content.split('\n') if l.strip()]
        if lines:
            # First non-empty line is usually the title
            title = lines[0]
            # Clean up title
            title = re.sub(r'^[第零一二三四五六七八九十百千万\d]+[章节回卷篇集部]\s*', '', title)
            title = title.strip('：:．. \t')
            if len(title) > 2 and len(title) < 100:
                return title

        # Fall back to filename
        return file_path.stem.replace('_', ' ').replace('-', ' ')

    def _extract_author(self, content: str) -> str:
        """Try to extract author from content."""
        patterns = [
            r'作者[：:]\s*(.+)',
            r'Author[：:]\s*(.+)',
            r'著\s*[者：:]*\s*(.+)',
            r'Written by\s+(.+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, content[:2000])
            if match:
                author = match.group(1).strip()
                if len(author) < 50:
                    return author
        return "Unknown"

    def _detect_chapters(self, content: str, language: str) -> List[Chapter]:
        """Detect and split content into chapters."""
        lines = content.split('\n')

        # Select appropriate patterns
        if language in ('zh', 'mixed'):
            patterns = self.ZH_CHAPTER_PATTERNS + self.EN_CHAPTER_PATTERNS
        else:
            patterns = self.EN_CHAPTER_PATTERNS

        compiled_patterns = [re.compile(p, re.MULTILINE | re.IGNORECASE) for p in patterns]

        # Find chapter boundaries
        chapter_starts = []
        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped:
                continue
            for pattern in compiled_patterns:
                if pattern.match(stripped):
                    chapter_starts.append((i, stripped))
                    break

        # If no chapters detected, split by size
        if not chapter_starts:
            return self._split_by_size(content)

        # Build chapters
        chapters = []
        for idx, (line_num, title) in enumerate(chapter_starts):
            start = line_num + 1  # Skip the title line
            end = chapter_starts[idx + 1][0] if idx + 1 < len(chapter_starts) else len(lines)

            chapter_content = '\n'.join(lines[start:end]).strip()
            # Clean title
            clean_title = re.sub(r'^[【\[]+|[】\]]+$', '', title).strip()

            chapters.append(Chapter(
                index=len(chapters),
                title=clean_title,
                content=chapter_content,
                start_position=start,
                end_position=end
            ))

        return chapters

    def _split_by_size(self, content: str, target_size: int = 5000) -> List[Chapter]:
        """Split content into chapters by approximate word count."""
        paragraphs = content.split('\n\n')
        chapters = []
        current_content = []
        current_size = 0

        for para in paragraphs:
            para_size = len(para.split())
            if current_size + para_size >= target_size and current_content:
                chapters.append(Chapter(
                    index=len(chapters),
                    title=f"Part {len(chapters) + 1}",
                    content='\n\n'.join(current_content).strip()
                ))
                current_content = [para]
                current_size = para_size
            else:
                current_content.append(para)
                current_size += para_size

        if current_content:
            chapters.append(Chapter(
                index=len(chapters),
                title=f"Part {len(chapters) + 1}",
                content='\n\n'.join(current_content).strip()
            ))

        return chapters

    def supported_extensions(self) -> list:
        return ['.txt', '.md']
