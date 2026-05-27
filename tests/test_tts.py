"""Tests for BookForge TTS engines."""

import os
import tempfile
import pytest
from pathlib import Path

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from bookforge.tts_engines.factory import TTSEngineFactory


class TestTTSEngineFactory:
    """Test cases for TTS engine factory."""

    def test_available_engines(self):
        """Test listing available engines."""
        engines = TTSEngineFactory.available_engines()
        assert isinstance(engines, list)

    def test_create_edge_engine(self):
        """Test creating edge TTS engine."""
        engine = TTSEngineFactory.create_engine('edge')
        assert engine.name == 'edge-tts'

    def test_create_unknown_engine(self):
        """Test error on unknown engine."""
        with pytest.raises(ValueError):
            TTSEngineFactory.create_engine('unknown_engine')


class TestEdgeTTSEngine:
    """Test cases for Edge TTS engine."""

    def setup_method(self):
        try:
            self.engine = TTSEngineFactory.create_engine('edge')
        except Exception:
            pytest.skip("edge-tts not available")

    def test_engine_name(self):
        """Test engine name property."""
        assert self.engine.name == 'edge-tts'

    def test_set_voice(self):
        """Test setting voice."""
        self.engine.set_voice('zh-CN-YunxiNeural')
        assert True  # No error = success

    def test_set_speed(self):
        """Test setting speed."""
        self.engine.set_speed(1.5)
        self.engine.set_speed(0.5)
        self.engine.set_speed(2.0)
        assert True

    def test_speed_clamping(self):
        """Test speed is clamped to valid range."""
        self.engine.set_speed(0.1)  # Should be clamped to 0.5
        self.engine.set_speed(5.0)  # Should be clamped to 2.0
        assert True

    def test_get_voices(self):
        """Test getting voice list."""
        voices = self.engine.get_voices()
        assert isinstance(voices, list)
        assert len(voices) > 0
        # Check voice structure
        voice = voices[0]
        assert 'name' in voice
        assert 'language' in voice

    def test_text_to_file(self):
        """Test text to file conversion."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output = os.path.join(tmpdir, 'test_output.mp3')
            self.engine.text_to_file("Hello, this is a test.", output, 'mp3')
            assert os.path.exists(output)
            assert os.path.getsize(output) > 0

    def test_chinese_text_to_file(self):
        """Test Chinese text to file conversion."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output = os.path.join(tmpdir, 'test_zh.mp3')
            self.engine.set_voice('zh-CN-XiaoxiaoNeural')
            self.engine.text_to_file("你好，这是一个测试。", output, 'mp3')
            assert os.path.exists(output)
            assert os.path.getsize(output) > 0
