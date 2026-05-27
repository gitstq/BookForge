"""
BookForge Core Engine - Main conversion orchestrator
"""

import os
import json
import time
import shutil
from pathlib import Path
from typing import Optional, Callable

from .models import (
    BookInfo, Chapter, ConversionConfig,
    ConversionProgress, ConversionResult
)
from ..parsers.factory import ParserFactory
from ..tts_engines.factory import TTSEngineFactory


class BookForgeEngine:
    """Main engine for converting ebooks to audiobooks."""

    def __init__(self):
        self._tts_cache = {}

    def convert(
        self,
        input_file: Path,
        book_info: BookInfo,
        config: ConversionConfig,
        progress_callback: Optional[Callable[[ConversionProgress], None]] = None
    ) -> ConversionResult:
        """
        Convert an ebook to audiobook.

        Args:
            input_file: Path to the input ebook file
            book_info: Parsed book information
            config: Conversion configuration
            progress_callback: Optional callback for progress updates

        Returns:
            ConversionResult with output details
        """
        start_time = time.time()

        # Create output directory
        book_name = self._sanitize_filename(book_info.title)
        output_dir = Path(config.output_dir) / book_name
        output_dir.mkdir(parents=True, exist_ok=True)

        # Create progress file for resume support
        progress_file = output_dir / ".bookforge_progress.json"
        completed_chapters = set()
        if config.resume and progress_file.exists():
            try:
                with open(progress_file, 'r') as f:
                    progress_data = json.load(f)
                    completed_chapters = set(progress_data.get('completed', []))
            except (json.JSONDecodeError, IOError):
                pass

        # Initialize TTS engine
        tts = TTSEngineFactory.create_engine(config.engine)
        if config.voice:
            tts.set_voice(config.voice)
        tts.set_speed(config.speed)

        # Prepare chapters for conversion
        chapters = book_info.chapters
        if not chapters:
            # If no chapters detected, treat entire book as one chapter
            chapters = [Chapter(
                index=0,
                title=book_info.title,
                content=book_info.full_text
            )]

        total_chapters = len(chapters)
        total_files = 0
        total_size = 0
        audio_files = []

        # Convert each chapter
        for i, chapter in enumerate(chapters):
            chapter_num = i + 1

            # Skip completed chapters if resuming
            if chapter_num in completed_chapters:
                chapter_audio = output_dir / f"chapter_{chapter_num:03d}.{config.audio_format}"
                if chapter_audio.exists():
                    audio_files.append(chapter_audio)
                    total_files += 1
                    total_size += chapter_audio.stat().st_size
                    continue

            # Update progress
            if progress_callback:
                progress_callback(ConversionProgress(
                    current=chapter_num,
                    total=total_chapters,
                    chapter_title=chapter.title or f"Chapter {chapter_num}",
                    message=f"Converting: {chapter.title or f'Chapter {chapter_num}'}"
                ))

            # Split chapter content into paragraphs for better TTS processing
            paragraphs = self._split_paragraphs(chapter.content, config.max_paragraph_length)

            if not paragraphs or not paragraphs[0].strip():
                continue

            chapter_audio = output_dir / f"chapter_{chapter_num:03d}.{config.audio_format}"

            try:
                # Convert chapter to audio
                tts.text_to_file(
                    text="\n\n".join(paragraphs),
                    output_file=str(chapter_audio),
                    audio_format=config.audio_format
                )

                audio_files.append(chapter_audio)
                total_files += 1
                total_size += chapter_audio.stat().st_size

                # Update progress file
                completed_chapters.add(chapter_num)
                self._save_progress(progress_file, list(completed_chapters), book_info.title)

            except Exception as e:
                # Save partial progress and continue
                self._save_progress(progress_file, list(completed_chapters), book_info.title)
                raise RuntimeError(f"Failed to convert chapter {chapter_num}: {e}") from e

        # Generate metadata file
        metadata = self._generate_metadata(book_info, config, audio_files)
        metadata_file = output_dir / "metadata.json"
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)

        # Clean up progress file
        if progress_file.exists():
            progress_file.unlink()

        duration = time.time() - start_time

        return ConversionResult(
            success=True,
            output_path=str(output_dir),
            total_files=total_files,
            total_size=total_size,
            duration_seconds=duration,
            chapters_processed=total_chapters
        )

    def _split_paragraphs(self, text: str, max_length: int = 2000) -> list:
        """Split text into paragraphs suitable for TTS processing."""
        if not text:
            return []

        # Normalize line endings
        text = text.replace('\r\n', '\n').replace('\r', '\n')

        # Split by double newlines (paragraph boundaries)
        paragraphs = text.split('\n\n')

        result = []
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            # If paragraph is too long, split by sentences
            if len(para) > max_length:
                sentences = self._split_sentences(para, max_length)
                result.extend(sentences)
            else:
                result.append(para)

        return result

    def _split_sentences(self, text: str, max_length: int) -> list:
        """Split long text into sentence-based chunks."""
        # Common sentence-ending punctuation
        import re
        sentences = re.split(r'(?<=[。！？.!?\n])', text)

        chunks = []
        current_chunk = ""

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            if len(current_chunk) + len(sentence) > max_length and current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = sentence
            else:
                current_chunk += sentence

        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        return chunks if chunks else [text[:max_length]]

    def _sanitize_filename(self, name: str) -> str:
        """Sanitize a string for use as a filename."""
        import re
        # Remove invalid characters
        name = re.sub(r'[<>:"/\\|?*]', '', name)
        # Replace spaces with underscores
        name = name.replace(' ', '_')
        # Limit length
        return name[:100] if name else "Untitled"

    def _save_progress(self, progress_file: Path, completed: list, title: str):
        """Save conversion progress to file."""
        try:
            with open(progress_file, 'w') as f:
                json.dump({
                    'title': title,
                    'completed': completed,
                    'timestamp': time.time()
                }, f)
        except IOError:
            pass

    def _generate_metadata(self, book_info: BookInfo, config: ConversionConfig, audio_files: list) -> dict:
        """Generate metadata for the audiobook."""
        return {
            'title': book_info.title,
            'author': book_info.author,
            'language': book_info.language,
            'generator': 'BookForge',
            'version': '1.0.0',
            'config': {
                'engine': config.engine,
                'voice': config.voice,
                'speed': config.speed,
                'audio_format': config.audio_format,
            },
            'chapters': [
                {
                    'index': i + 1,
                    'title': ch.title or f"Chapter {i + 1}",
                    'file': f.name
                }
                for i, (ch, f) in enumerate(zip(book_info.chapters, audio_files))
            ],
            'total_chapters': len(audio_files),
            'total_words': book_info.total_words,
        }
