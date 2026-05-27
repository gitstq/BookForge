"""
BookForge CLI Handler - Command line interface implementation
"""

import os
import sys
import time
import json
from pathlib import Path
from typing import Optional, List

from .core.engine import BookForgeEngine
from .core.models import BookInfo, ConversionConfig, ConversionProgress
from .parsers.factory import ParserFactory
from .tts_engines.factory import TTSEngineFactory


class CLIHandler:
    """Handles all CLI commands for BookForge."""

    def __init__(self):
        self.engine = BookForgeEngine()

    def convert(
        self,
        input_path: str,
        output_dir: Optional[str] = None,
        voice: Optional[str] = None,
        speed: float = 1.0,
        engine: str = 'edge',
        audio_format: str = 'mp3',
        detect_chapters: bool = True,
        language: Optional[str] = None,
        resume: bool = False
    ):
        """Convert a single ebook to audiobook."""
        input_file = Path(input_path)

        if not input_file.exists():
            print(f"❌ File not found: {input_path}")
            sys.exit(1)

        if not input_file.suffix.lower()[1:] in ('txt', 'epub', 'pdf', 'md'):
            print(f"❌ Unsupported file format: {input_file.suffix}")
            print("   Supported formats: .txt, .epub, .pdf, .md")
            sys.exit(1)

        # Determine output directory
        if output_dir is None:
            output_dir = str(input_file.parent)
        os.makedirs(output_dir, exist_ok=True)

        # Show book info
        print(f"\n📖 BookForge - Ebook to Audiobook Converter")
        print(f"{'=' * 50}")

        try:
            parser = ParserFactory.create_parser(input_file)
            book_info = parser.parse(input_file)
        except Exception as e:
            print(f"❌ Failed to parse ebook: {e}")
            sys.exit(1)

        print(f"📚 Title:    {book_info.title}")
        print(f"✍️  Author:   {book_info.author}")
        print(f"📄 Chapters: {len(book_info.chapters)}")
        print(f"📝 Words:    {book_info.total_words:,}")
        print(f"🌐 Language: {book_info.language}")
        print(f"{'=' * 50}")

        # Create config
        config = ConversionConfig(
            voice=voice,
            speed=max(0.5, min(2.0, speed)),
            engine=engine,
            audio_format=audio_format,
            detect_chapters=detect_chapters,
            language=language,
            output_dir=output_dir,
            resume=resume
        )

        # Start conversion
        print(f"\n🚀 Starting conversion...")
        print(f"   Engine: {config.engine}")
        print(f"   Format: {config.audio_format}")
        print(f"   Speed:  {config.speed}x")
        print()

        start_time = time.time()

        def progress_callback(progress: ConversionProgress):
            elapsed = time.time() - start_time
            if progress.total > 0:
                pct = progress.current / progress.total * 100
                eta = (elapsed / progress.current * (progress.total - progress.current)) if progress.current > 0 else 0
                bar_len = 30
                filled = int(bar_len * pct / 100)
                bar = '█' * filled + '░' * (bar_len - filled)
                sys.stdout.write(
                    f"\r   [{bar}] {pct:5.1f}% | "
                    f"Chapter {progress.current}/{progress.total} | "
                    f"ETA: {self._format_time(eta)} | "
                    f"Elapsed: {self._format_time(elapsed)}"
                )
                sys.stdout.flush()
            else:
                print(f"   Processing: {progress.message}")

        try:
            result = self.engine.convert(
                input_file=input_file,
                book_info=book_info,
                config=config,
                progress_callback=progress_callback
            )
            print(f"\n\n✅ Conversion completed!")
            elapsed = time.time() - start_time
            print(f"   Output:   {result.output_path}")
            print(f"   Duration: {self._format_time(elapsed)}")
            print(f"   Files:    {result.total_files} audio files")
            print(f"   Size:     {self._format_size(result.total_size)}")
        except Exception as e:
            print(f"\n\n❌ Conversion failed: {e}")
            sys.exit(1)

    def batch_convert(
        self,
        input_dir: str,
        output_dir: Optional[str] = None,
        voice: Optional[str] = None,
        speed: float = 1.0,
        engine: str = 'edge',
        audio_format: str = 'mp3',
        recursive: bool = False
    ):
        """Batch convert ebooks in a directory."""
        dir_path = Path(input_dir)

        if not dir_path.exists():
            print(f"❌ Directory not found: {input_dir}")
            sys.exit(1)

        # Find ebook files
        supported_ext = {'.txt', '.epub', '.pdf', '.md'}
        if recursive:
            files = [f for f in dir_path.rglob('*') if f.suffix.lower() in supported_ext]
        else:
            files = [f for f in dir_path.iterdir() if f.suffix.lower() in supported_ext]

        if not files:
            print(f"❌ No ebook files found in: {input_dir}")
            sys.exit(1)

        files.sort()
        print(f"\n📖 BookForge - Batch Conversion")
        print(f"{'=' * 50}")
        print(f"📁 Found {len(files)} ebook(s)")
        print(f"{'=' * 50}\n")

        success_count = 0
        fail_count = 0
        total_start = time.time()

        for i, file in enumerate(files, 1):
            print(f"\n[{i}/{len(files)}] Processing: {file.name}")
            print(f"{'-' * 40}")

            try:
                parser = ParserFactory.create_parser(file)
                book_info = parser.parse(file)

                config = ConversionConfig(
                    voice=voice,
                    speed=speed,
                    engine=engine,
                    audio_format=audio_format,
                    output_dir=output_dir or str(file.parent),
                    detect_chapters=True
                )

                result = self.engine.convert(
                    input_file=file,
                    book_info=book_info,
                    config=config
                )
                print(f"   ✅ Done: {result.output_path}")
                success_count += 1
            except Exception as e:
                print(f"   ❌ Failed: {e}")
                fail_count += 1

        total_elapsed = time.time() - total_start
        print(f"\n{'=' * 50}")
        print(f"📊 Batch Summary:")
        print(f"   Total:    {len(files)}")
        print(f"   Success:  {success_count}")
        print(f"   Failed:   {fail_count}")
        print(f"   Duration: {self._format_time(total_elapsed)}")

    def list_voices(self, engine: str = 'edge', lang: Optional[str] = None):
        """List available TTS voices."""
        print(f"\n🎤 Available Voices ({engine})")
        print(f"{'=' * 70}")

        try:
            tts = TTSEngineFactory.create_engine(engine)
            voices = tts.get_voices()

            if lang:
                voices = [v for v in voices if lang.lower() in v.get('language', '').lower()]

            if not voices:
                print(f"   No voices found for language filter: {lang}")
                return

            # Group by language
            lang_groups = {}
            for voice in voices:
                language = voice.get('language', 'Unknown')
                if language not in lang_groups:
                    lang_groups[language] = []
                lang_groups[language].append(voice)

            for language, voice_list in sorted(lang_groups.items()):
                print(f"\n🌐 {language}")
                for voice in voice_list[:10]:  # Show max 10 per language
                    name = voice.get('name', voice.get('id', 'Unknown'))
                    gender = voice.get('gender', '')
                    tag = f" ({gender})" if gender else ""
                    print(f"   • {name}{tag}")
                if len(voice_list) > 10:
                    print(f"   ... and {len(voice_list) - 10} more voices")

        except Exception as e:
            print(f"❌ Failed to list voices: {e}")
            print(f"   Make sure you have internet connection for edge-tts voices.")
            sys.exit(1)

    def start_web(self, host: str = '0.0.0.0', port: int = 8080):
        """Start the Web UI server."""
        print(f"\n🌐 BookForge Web UI")
        print(f"{'=' * 50}")
        print(f"   Starting server at http://{host}:{port}")
        print(f"   Press Ctrl+C to stop")
        print(f"{'=' * 50}\n")

        try:
            from .web.server import WebServer
            server = WebServer(host=host, port=port)
            server.start()
        except ImportError:
            print("❌ Web UI dependencies not installed.")
            print("   Install with: pip install bookforge[web]")
            sys.exit(1)
        except Exception as e:
            print(f"❌ Failed to start web server: {e}")
            sys.exit(1)

    def show_info(self, input_path: str):
        """Show ebook information."""
        input_file = Path(input_path)

        if not input_file.exists():
            print(f"❌ File not found: {input_path}")
            sys.exit(1)

        try:
            parser = ParserFactory.create_parser(input_file)
            book_info = parser.parse(input_file)
        except Exception as e:
            print(f"❌ Failed to parse ebook: {e}")
            sys.exit(1)

        print(f"\n📖 Book Information")
        print(f"{'=' * 50}")
        print(f"📚 Title:      {book_info.title}")
        print(f"✍️  Author:     {book_info.author}")
        print(f"🌐 Language:   {book_info.language}")
        print(f"📄 Chapters:   {len(book_info.chapters)}")
        print(f"📝 Total Words: {book_info.total_words:,}")
        print(f"📏 File Size:  {self._format_size(input_file.stat().st_size)}")
        print(f"\n📋 Chapter List:")
        print(f"{'-' * 50}")

        for i, chapter in enumerate(book_info.chapters, 1):
            word_count = len(chapter.content.split()) if chapter.content else 0
            preview = (chapter.content[:60] + '...') if chapter.content and len(chapter.content) > 60 else (chapter.content or '')
            print(f"   {i:3d}. {chapter.title or 'Untitled'}")
            print(f"        Words: {word_count:,} | {preview}")

        print(f"\n📊 Estimated Audio Duration:")
        avg_words_per_min = 150
        total_minutes = book_info.total_words / avg_words_per_min
        hours = int(total_minutes // 60)
        minutes = int(total_minutes % 60)
        print(f"   ~{hours}h {minutes}m (at 150 words/min, 1.0x speed)")

    @staticmethod
    def _format_time(seconds: float) -> str:
        """Format seconds to human-readable time."""
        if seconds < 60:
            return f"{seconds:.0f}s"
        elif seconds < 3600:
            return f"{seconds // 60:.0f}m {seconds % 60:.0f}s"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            return f"{hours}h {minutes}m"

    @staticmethod
    def _format_size(size_bytes: int) -> str:
        """Format bytes to human-readable size."""
        for unit in ('B', 'KB', 'MB', 'GB'):
            if size_bytes < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} TB"
