"""
TTS Engine Factory - Creates appropriate TTS engine
"""

from ..tts_engines.base import BaseTTSEngine


class TTSEngineFactory:
    """Factory for creating TTS engines."""

    _engines = {}

    @classmethod
    def register(cls, name: str, engine_class):
        """Register a TTS engine."""
        cls._engines[name.lower()] = engine_class

    @classmethod
    def create_engine(cls, name: str = 'edge') -> BaseTTSEngine:
        """Create a TTS engine by name."""
        cls._discover_engines()

        if name.lower() in cls._engines:
            return cls._engines[name.lower()]()

        available = ', '.join(sorted(cls._engines.keys()))
        raise ValueError(
            f"Unknown TTS engine: {name}\n"
            f"Available engines: {available}"
        )

    @classmethod
    def _discover_engines(cls):
        """Discover and register built-in TTS engines."""
        if cls._engines:
            return

        try:
            from ..tts_engines.edge_tts import EdgeTTSEngine
            cls.register('edge', EdgeTTSEngine)
        except ImportError:
            pass

        try:
            from ..tts_engines.local_tts import LocalTTSEngine
            cls.register('local', LocalTTSEngine)
        except ImportError:
            pass

    @classmethod
    def available_engines(cls) -> list:
        """Get list of available engine names."""
        cls._discover_engines()
        return sorted(cls._engines.keys())
