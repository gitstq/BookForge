"""
BookForge - Lightweight Ebook to Audiobook Intelligent Engine
轻量级电子书转有声书智能引擎

A zero-GPU-dependency tool that converts ebooks (TXT/EPUB/PDF) to audiobooks
with intelligent chapter detection, multiple TTS engines, and batch processing.
"""

import argparse
import sys
import os

# Add src to path for development
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


def main():
    """Main entry point for BookForge CLI."""
    parser = argparse.ArgumentParser(
        prog='bookforge',
        description='📖 BookForge - Lightweight Ebook to Audiobook Intelligent Engine\n'
                    '轻量级电子书转有声书智能引擎',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  bookforge convert book.txt                    # Convert TXT to audiobook
  bookforge convert book.epub --voice zh-CN-XiaoxiaoNeural  # Specify voice
  bookforge convert book.pdf --speed 1.2         # Adjust speech speed
  bookforge batch ./books/ --output ./audiobooks/  # Batch convert
  bookforge voices                              # List available voices
  bookforge web                                 # Start Web UI
  bookforge info book.epub                      # Show book info
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Convert command
    convert_parser = subparsers.add_parser('convert', help='Convert ebook to audiobook')
    convert_parser.add_argument('input', help='Path to ebook file (TXT/EPUB/PDF)')
    convert_parser.add_argument('-o', '--output', help='Output directory (default: same as input)')
    convert_parser.add_argument('-v', '--voice', help='TTS voice name')
    convert_parser.add_argument('-s', '--speed', type=float, default=1.0, help='Speech speed (0.5-2.0, default: 1.0)')
    convert_parser.add_argument('-e', '--engine', default='edge', choices=['edge', 'local'], help='TTS engine (default: edge)')
    convert_parser.add_argument('-f', '--format', default='mp3', choices=['mp3', 'wav', 'ogg'], help='Audio format (default: mp3)')
    convert_parser.add_argument('--no-chapters', action='store_true', help='Disable chapter detection')
    convert_parser.add_argument('--lang', help='Force language (auto/zh/en, default: auto)')
    convert_parser.add_argument('--resume', action='store_true', help='Resume from last progress')

    # Batch command
    batch_parser = subparsers.add_parser('batch', help='Batch convert ebooks')
    batch_parser.add_argument('input_dir', help='Directory containing ebooks')
    batch_parser.add_argument('-o', '--output', help='Output directory')
    batch_parser.add_argument('-v', '--voice', help='TTS voice name')
    batch_parser.add_argument('-s', '--speed', type=float, default=1.0, help='Speech speed')
    batch_parser.add_argument('-e', '--engine', default='edge', choices=['edge', 'local'], help='TTS engine')
    batch_parser.add_argument('-f', '--format', default='mp3', choices=['mp3', 'wav', 'ogg'], help='Audio format')
    batch_parser.add_argument('--recursive', action='store_true', help='Search subdirectories')

    # Voices command
    voices_parser = subparsers.add_parser('voices', help='List available TTS voices')
    voices_parser.add_argument('-l', '--lang', help='Filter by language (e.g., zh, en)')
    voices_parser.add_argument('-e', '--engine', default='edge', choices=['edge', 'local'], help='TTS engine')

    # Web command
    web_parser = subparsers.add_parser('web', help='Start Web UI')
    web_parser.add_argument('-p', '--port', type=int, default=8080, help='Web server port (default: 8080)')
    web_parser.add_argument('-H', '--host', default='0.0.0.0', help='Web server host (default: 0.0.0.0)')

    # Info command
    info_parser = subparsers.add_parser('info', help='Show ebook information')
    info_parser.add_argument('input', help='Path to ebook file')

    # Version
    parser.add_argument('-V', '--version', action='version', version=f'%(prog)s {__import__("bookforge").__version__}')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Import CLI handler after parsing to speed up help display
    from bookforge.cli import CLIHandler
    handler = CLIHandler()

    try:
        if args.command == 'convert':
            handler.convert(
                input_path=args.input,
                output_dir=args.output,
                voice=args.voice,
                speed=args.speed,
                engine=args.engine,
                audio_format=args.format,
                detect_chapters=not args.no_chapters,
                language=args.lang,
                resume=args.resume
            )
        elif args.command == 'batch':
            handler.batch_convert(
                input_dir=args.input_dir,
                output_dir=args.output,
                voice=args.voice,
                speed=args.speed,
                engine=args.engine,
                audio_format=args.format,
                recursive=args.recursive
            )
        elif args.command == 'voices':
            handler.list_voices(engine=args.engine, lang=args.lang)
        elif args.command == 'web':
            handler.start_web(host=args.host, port=args.port)
        elif args.command == 'info':
            handler.show_info(args.input)
    except KeyboardInterrupt:
        print("\n⚠️  Operation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
