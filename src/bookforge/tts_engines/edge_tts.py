"""
Edge TTS Engine - Uses Microsoft Edge's online TTS service (free, no API key needed)
"""

import asyncio
import tempfile
import os
from typing import List, Optional

from .base import BaseTTSEngine


class EdgeTTSEngine(BaseTTSEngine):
    """
    TTS engine using Microsoft Edge's online text-to-speech service.
    
    Features:
    - Free to use, no API key required
    - High-quality natural voices
    - 400+ voices in 140+ languages
    - Supports SSML
    - Fast and reliable
    """

    def __init__(self):
        self._voice = "zh-CN-XiaoxiaoNeural"  # Default: Chinese female voice
        self._speed = 1.0
        self._pitch = "+0Hz"
        self._rate = "+0%"
        self._voices_cache: Optional[List[dict]] = None

    @property
    def name(self) -> str:
        return "edge-tts"

    def text_to_file(self, text: str, output_file: str, audio_format: str = 'mp3') -> str:
        """Convert text to audio file using edge-tts."""
        try:
            import edge_tts
        except ImportError:
            raise ImportError(
                "edge-tts is not installed. Install it with:\n"
                "  pip install edge-tts"
            )

        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_file) or '.', exist_ok=True)

        # Adjust output format
        actual_output = output_file
        if audio_format in ('wav', 'ogg'):
            # edge-tts outputs mp3, we'll convert if needed
            actual_output = output_file.rsplit('.', 1)[0] + '.mp3'

        # Run async function
        result = asyncio.run(self._synthesize(text, actual_output))

        # Convert format if needed
        if audio_format != 'mp3' and os.path.exists(actual_output):
            converted = self._convert_format(actual_output, output_file, audio_format)
            if converted and actual_output != output_file:
                try:
                    os.remove(actual_output)
                except OSError:
                    pass

        return output_file

    async def _synthesize(self, text: str, output_file: str) -> str:
        """Async synthesis using edge-tts."""
        import edge_tts

        # Build rate string from speed
        rate_percent = int((self._speed - 1.0) * 100)
        rate_str = f"+{rate_percent}%" if rate_percent >= 0 else f"{rate_percent}%"

        communicate = edge_tts.Communicate(
            text=text,
            voice=self._voice,
            rate=rate_str,
            pitch=self._pitch
        )

        await communicate.save(output_file)
        return output_file

    def _convert_format(self, input_file: str, output_file: str, target_format: str) -> bool:
        """Convert audio format using pydub or ffmpeg."""
        try:
            from pydub import AudioSegment
            audio = AudioSegment.from_mp3(input_file)
            audio.export(output_file, format=target_format)
            return True
        except ImportError:
            # Try ffmpeg directly
            try:
                import subprocess
                subprocess.run(
                    ['ffmpeg', '-y', '-i', input_file, output_file],
                    capture_output=True, check=True
                )
                return True
            except (FileNotFoundError, subprocess.CalledProcessError):
                # If conversion fails, just rename to mp3
                import shutil
                shutil.copy2(input_file, output_file)
                return True

    def get_voices(self) -> List[dict]:
        """Get list of available voices."""
        if self._voices_cache is not None:
            return self._voices_cache

        try:
            import edge_tts
        except ImportError:
            return []

        async def _get_voices():
            voices = await edge_tts.list_voices()
            return [
                {
                    'name': v.get('ShortName', ''),
                    'id': v.get('ShortName', ''),
                    'language': v.get('Locale', ''),
                    'gender': v.get('Gender', ''),
                }
                for v in voices
            ]

        self._voices_cache = asyncio.run(_get_voices())
        return self._voices_cache

    def set_voice(self, voice_name: str):
        """Set the TTS voice."""
        self._voice = voice_name
        self._voices_cache = None  # Reset cache

    def set_speed(self, speed: float):
        """Set speech speed (0.5 - 2.0)."""
        self._speed = max(0.5, min(2.0, speed))
