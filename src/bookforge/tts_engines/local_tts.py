"""
Local TTS Engine - Uses pyttsx3 for offline text-to-speech
"""

import os
from typing import List, Optional

from .base import BaseTTSEngine


class LocalTTSEngine(BaseTTSEngine):
    """
    TTS engine using pyttsx3 for offline text-to-speech.
    
    Features:
    - Completely offline, no internet required
    - Uses system TTS engines (SAPI on Windows, NSSpeechSynthesizer on macOS, espeak on Linux)
    - Zero cost
    - Lower quality than edge-tts but works everywhere
    """

    def __init__(self):
        self._voice = None
        self._speed = 1.0
        self._engine = None
        self._voices_cache: Optional[List[dict]] = None

    def _init_engine(self):
        """Lazy initialization of pyttsx3 engine."""
        if self._engine is None:
            try:
                import pyttsx3
                self._engine = pyttsx3.init()
            except ImportError:
                raise ImportError(
                    "pyttsx3 is not installed. Install it with:\n"
                    "  pip install pyttsx3\n"
                    "Note: On Linux, you may also need: sudo apt-get install espeak"
                )
            except Exception as e:
                raise RuntimeError(f"Failed to initialize pyttsx3: {e}") from e

    @property
    def name(self) -> str:
        return "local-tts"

    def text_to_file(self, text: str, output_file: str, audio_format: str = 'mp3') -> str:
        """Convert text to audio file using pyttsx3."""
        self._init_engine()

        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_file) or '.', exist_ok=True)

        # pyttsx3 only supports wav natively
        wav_file = output_file.rsplit('.', 1)[0] + '.wav' if audio_format != 'wav' else output_file

        self._engine.save_to_file(text, wav_file)
        self._engine.runAndWait()

        # Convert to target format if needed
        if audio_format != 'wav' and os.path.exists(wav_file):
            self._convert_format(wav_file, output_file, audio_format)
            if wav_file != output_file:
                try:
                    os.remove(wav_file)
                except OSError:
                    pass

        return output_file

    def _convert_format(self, input_file: str, output_file: str, target_format: str) -> bool:
        """Convert audio format."""
        try:
            from pydub import AudioSegment
            audio = AudioSegment.from_wav(input_file)
            audio.export(output_file, format=target_format)
            return True
        except ImportError:
            try:
                import subprocess
                subprocess.run(
                    ['ffmpeg', '-y', '-i', input_file, output_file],
                    capture_output=True, check=True
                )
                return True
            except (FileNotFoundError, subprocess.CalledProcessError):
                import shutil
                shutil.copy2(input_file, output_file)
                return True

    def get_voices(self) -> List[dict]:
        """Get list of available system voices."""
        if self._voices_cache is not None:
            return self._voices_cache

        self._init_engine()
        voices = self._engine.getProperty('voices')

        self._voices_cache = [
            {
                'name': v.name,
                'id': v.id,
                'language': v.languages[0] if v.languages else 'unknown',
                'gender': v.gender if hasattr(v, 'gender') else '',
            }
            for v in voices
        ]

        return self._voices_cache

    def set_voice(self, voice_name: str):
        """Set the TTS voice by name or ID."""
        self._init_engine()
        voices = self._engine.getProperty('voices')

        # Try to find voice by name or ID
        for v in voices:
            if voice_name.lower() in v.name.lower() or voice_name.lower() in v.id.lower():
                self._engine.setProperty('voice', v.id)
                self._voice = v.id
                return

        # If not found, try setting directly
        self._engine.setProperty('voice', voice_name)
        self._voice = voice_name

    def set_speed(self, speed: float):
        """Set speech speed (0.5 - 2.0)."""
        self._init_engine()
        self._speed = max(0.5, min(2.0, speed))
        # pyttsx3 rate: 200 is normal, lower is faster
        rate = int(200 / self._speed)
        self._engine.setProperty('rate', rate)
