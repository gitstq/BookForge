"""
Base TTS Engine - Abstract base class for TTS engines
"""

from abc import ABC, abstractmethod
from typing import List, Optional


class BaseTTSEngine(ABC):
    """Abstract base class for TTS engines."""

    @abstractmethod
    def text_to_file(self, text: str, output_file: str, audio_format: str = 'mp3') -> str:
        """
        Convert text to audio file.

        Args:
            text: Input text to synthesize
            output_file: Output file path
            audio_format: Output audio format (mp3, wav, ogg)

        Returns:
            Path to the generated audio file
        """
        pass

    @abstractmethod
    def get_voices(self) -> List[dict]:
        """Get list of available voices."""
        pass

    @abstractmethod
    def set_voice(self, voice_name: str):
        """Set the TTS voice."""
        pass

    @abstractmethod
    def set_speed(self, speed: float):
        """Set speech speed (0.5 - 2.0)."""
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Engine name."""
        pass
