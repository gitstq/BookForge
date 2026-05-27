"""
BookForge Web Server - Built-in web UI for audiobook conversion
"""

import json
import os
import sys
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Optional
from urllib.parse import urlparse, parse_qs
from pathlib import Path

from ..core.models import ConversionConfig, ConversionProgress
from ..parsers.factory import ParserFactory
from ..tts_engines.factory import TTSEngineFactory


class WebRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler for BookForge Web UI."""

    # Shared state between requests
    conversion_status = {
        'running': False,
        'progress': 0,
        'current_chapter': 0,
        'total_chapters': 0,
        'message': '',
        'output_path': '',
        'error': None
    }

    def log_message(self, format, *args):
        """Suppress default logging."""
        pass

    def do_GET(self):
        """Handle GET requests."""
        parsed = urlparse(self.path)

        if parsed.path == '/' or parsed.path == '/index.html':
            self._serve_html()
        elif parsed.path == '/api/status':
            self._serve_json(self.conversion_status)
        elif parsed.path == '/api/voices':
            engine = parse_qs(parsed.query).get('engine', ['edge'])[0]
            try:
                tts = TTSEngineFactory.create_engine(engine)
                voices = tts.get_voices()
                self._serve_json({'voices': voices})
            except Exception as e:
                self._serve_json({'error': str(e)}, status=500)
        elif parsed.path.startswith('/api/info'):
            file_path = parse_qs(parsed.query).get('file', [None])[0]
            if file_path and os.path.exists(file_path):
                try:
                    parser = ParserFactory.create_parser(Path(file_path))
                    info = parser.parse(Path(file_path))
                    self._serve_json({
                        'title': info.title,
                        'author': info.author,
                        'language': info.language,
                        'chapters': len(info.chapters),
                        'total_words': info.total_words,
                        'chapter_list': [
                            {'index': i + 1, 'title': ch.title or f'Chapter {i + 1}'}
                            for i, ch in enumerate(info.chapters)
                        ]
                    })
                except Exception as e:
                    self._serve_json({'error': str(e)}, status=500)
            else:
                self._serve_json({'error': 'File not found'}, status=404)
        else:
            self._serve_json({'error': 'Not found'}, status=404)

    def do_POST(self):
        """Handle POST requests."""
        parsed = urlparse(self.path)
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length)

        try:
            data = json.loads(body) if body else {}
        except json.JSONDecodeError:
            self._serve_json({'error': 'Invalid JSON'}, status=400)
            return

        if parsed.path == '/api/convert':
            self._handle_convert(data)
        elif parsed.path == '/api/cancel':
            self.conversion_status['running'] = False
            self.conversion_status['message'] = 'Cancelled'
            self._serve_json({'status': 'cancelled'})
        else:
            self._serve_json({'error': 'Not found'}, status=404)

    def _handle_convert(self, data: dict):
        """Handle conversion request."""
        if self.conversion_status['running']:
            self._serve_json({'error': 'Conversion already in progress'}, status=409)
            return

        file_path = data.get('file')
        if not file_path or not os.path.exists(file_path):
            self._serve_json({'error': 'File not found'}, status=400)
            return

        # Start conversion in background thread
        thread = threading.Thread(
            target=self._run_conversion,
            args=(data,),
            daemon=True
        )
        thread.start()

        self._serve_json({'status': 'started'})

    def _run_conversion(self, data: dict):
        """Run conversion in background thread."""
        from ..core.engine import BookForgeEngine

        file_path = data.get('file')
        output_dir = data.get('output_dir', '')
        voice = data.get('voice')
        speed = float(data.get('speed', 1.0))
        engine = data.get('engine', 'edge')
        audio_format = data.get('format', 'mp3')

        self.conversion_status.update({
            'running': True,
            'progress': 0,
            'current_chapter': 0,
            'total_chapters': 0,
            'message': 'Starting...',
            'output_path': '',
            'error': None
        })

        try:
            parser = ParserFactory.create_parser(Path(file_path))
            book_info = parser.parse(Path(file_path))

            config = ConversionConfig(
                voice=voice,
                speed=speed,
                engine=engine,
                audio_format=audio_format,
                output_dir=output_dir or str(Path(file_path).parent)
            )

            engine_obj = BookForgeEngine()

            def progress_cb(progress: ConversionProgress):
                self.conversion_status['progress'] = progress.percentage
                self.conversion_status['current_chapter'] = progress.current
                self.conversion_status['total_chapters'] = progress.total
                self.conversion_status['message'] = progress.message

            result = engine_obj.convert(
                input_file=Path(file_path),
                book_info=book_info,
                config=config,
                progress_callback=progress_cb
            )

            self.conversion_status.update({
                'running': False,
                'progress': 100,
                'message': 'Completed!',
                'output_path': result.output_path,
                'error': None
            })

        except Exception as e:
            self.conversion_status.update({
                'running': False,
                'error': str(e),
                'message': f'Error: {e}'
            })

    def _serve_html(self):
        """Serve the main HTML page."""
        html = self._get_html_template()
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))

    def _serve_json(self, data: dict, status: int = 200):
        """Serve JSON response."""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))

    def _get_html_template(self) -> str:
        """Get the HTML template for the web UI."""
        return '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>BookForge - Ebook to Audiobook Converter</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh; padding: 20px;
        }
        .container { max-width: 800px; margin: 0 auto; }
        .card {
            background: white; border-radius: 16px; padding: 32px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.15); margin-bottom: 20px;
        }
        h1 { text-align: center; color: #333; margin-bottom: 8px; font-size: 28px; }
        .subtitle { text-align: center; color: #888; margin-bottom: 24px; }
        .form-group { margin-bottom: 16px; }
        label { display: block; font-weight: 600; color: #555; margin-bottom: 6px; }
        input, select {
            width: 100%; padding: 12px; border: 2px solid #e0e0e0;
            border-radius: 8px; font-size: 14px; transition: border-color 0.3s;
        }
        input:focus, select:focus { border-color: #667eea; outline: none; }
        .btn {
            width: 100%; padding: 14px; border: none; border-radius: 8px;
            font-size: 16px; font-weight: 600; cursor: pointer; transition: all 0.3s;
        }
        .btn-primary { background: linear-gradient(135deg, #667eea, #764ba2); color: white; }
        .btn-primary:hover { transform: translateY(-2px); box-shadow: 0 8px 25px rgba(102,126,234,0.4); }
        .btn-primary:disabled { opacity: 0.6; cursor: not-allowed; transform: none; }
        .btn-danger { background: #ff4757; color: white; margin-top: 8px; }
        .progress-bar {
            width: 100%; height: 24px; background: #f0f0f0;
            border-radius: 12px; overflow: hidden; margin: 16px 0;
        }
        .progress-fill {
            height: 100%; background: linear-gradient(135deg, #667eea, #764ba2);
            border-radius: 12px; transition: width 0.5s ease;
            display: flex; align-items: center; justify-content: center;
            color: white; font-size: 12px; font-weight: 600;
        }
        .status { text-align: center; color: #666; margin: 12px 0; }
        .info-card {
            background: #f8f9fa; border-radius: 8px; padding: 16px;
            margin: 16px 0; display: none;
        }
        .info-card h3 { color: #333; margin-bottom: 8px; }
        .info-item { display: flex; justify-content: space-between; padding: 4px 0; color: #555; }
        .chapter-list { max-height: 200px; overflow-y: auto; margin-top: 8px; }
        .chapter-item { padding: 4px 0; color: #666; font-size: 13px; border-bottom: 1px solid #eee; }
        .error { color: #ff4757; text-align: center; padding: 12px; }
        .success { color: #2ed573; text-align: center; padding: 12px; }
        .row { display: flex; gap: 12px; }
        .row > * { flex: 1; }
        .badge {
            display: inline-block; padding: 2px 8px; border-radius: 12px;
            font-size: 12px; background: #667eea; color: white;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="card">
            <h1>📖 BookForge</h1>
            <p class="subtitle">轻量级电子书转有声书智能引擎 | Ebook to Audiobook Converter</p>

            <div class="form-group">
                <label>📁 Ebook File Path / 电子书文件路径</label>
                <input type="text" id="filePath" placeholder="/path/to/book.txt or book.epub">
            </div>

            <div class="form-group">
                <button class="btn btn-primary" onclick="loadInfo()" style="background: #f0f0f0; color: #333;">
                    📋 Load Book Info / 加载书籍信息
                </button>
            </div>

            <div class="info-card" id="bookInfo">
                <h3>📚 Book Information</h3>
                <div class="info-item"><span>Title:</span><span id="infoTitle">-</span></div>
                <div class="info-item"><span>Author:</span><span id="infoAuthor">-</span></div>
                <div class="info-item"><span>Language:</span><span id="infoLang">-</span></div>
                <div class="info-item"><span>Chapters:</span><span id="infoChapters">-</span></div>
                <div class="info-item"><span>Words:</span><span id="infoWords">-</span></div>
                <div class="chapter-list" id="chapterList"></div>
            </div>

            <div class="row">
                <div class="form-group">
                    <label>🎤 TTS Voice</label>
                    <select id="voice"><option value="">Loading...</option></select>
                </div>
                <div class="form-group">
                    <label>⚡ Speed / 语速</label>
                    <select id="speed">
                        <option value="0.5">0.5x (Slow)</option>
                        <option value="0.75">0.75x</option>
                        <option value="1.0" selected>1.0x (Normal)</option>
                        <option value="1.25">1.25x</option>
                        <option value="1.5">1.5x (Fast)</option>
                        <option value="2.0">2.0x (Very Fast)</option>
                    </select>
                </div>
            </div>

            <div class="row">
                <div class="form-group">
                    <label>🔧 Engine</label>
                    <select id="engine">
                        <option value="edge">Edge TTS (Online, High Quality)</option>
                        <option value="local">Local TTS (Offline)</option>
                    </select>
                </div>
                <div class="form-group">
                    <label>🎵 Format</label>
                    <select id="format">
                        <option value="mp3">MP3</option>
                        <option value="wav">WAV</option>
                        <option value="ogg">OGG</option>
                    </select>
                </div>
            </div>

            <div class="form-group">
                <label>📂 Output Directory / 输出目录</label>
                <input type="text" id="outputDir" placeholder="(Default: same as input file)">
            </div>

            <button class="btn btn-primary" id="convertBtn" onclick="startConvert()">
                🚀 Start Conversion / 开始转换
            </button>
            <button class="btn btn-danger" id="cancelBtn" onclick="cancelConvert()" style="display:none;">
                ⏹ Cancel / 取消
            </button>

            <div id="progressSection" style="display:none;">
                <div class="progress-bar">
                    <div class="progress-fill" id="progressFill" style="width:0%">0%</div>
                </div>
                <div class="status" id="statusText">Preparing...</div>
            </div>

            <div id="resultSection" style="display:none;"></div>
        </div>
    </div>

    <script>
        let pollInterval = null;

        async function loadVoices() {
            const engine = document.getElementById('engine').value;
            const sel = document.getElementById('voice');
            sel.innerHTML = '<option value="">Loading...</option>';
            try {
                const resp = await fetch('/api/voices?engine=' + engine);
                const data = await resp.json();
                if (data.voices) {
                    sel.innerHTML = '';
                    const langs = {};
                    data.voices.forEach(v => {
                        const lang = v.language || 'Unknown';
                        if (!langs[lang]) langs[lang] = [];
                        langs[lang].push(v);
                    });
                    Object.keys(langs).sort().forEach(lang => {
                        const group = document.createElement('optgroup');
                        group.label = lang;
                        langs[lang].forEach(v => {
                            const opt = document.createElement('option');
                            opt.value = v.name;
                            opt.textContent = v.name + (v.gender ? ' (' + v.gender + ')' : '');
                            group.appendChild(opt);
                        });
                        sel.appendChild(group);
                    });
                }
            } catch(e) {
                sel.innerHTML = '<option value="">Failed to load voices</option>';
            }
        }

        async function loadInfo() {
            const file = document.getElementById('filePath').value;
            if (!file) return alert('Please enter file path');
            try {
                const resp = await fetch('/api/info?file=' + encodeURIComponent(file));
                const data = await resp.json();
                if (data.error) return alert(data.error);
                document.getElementById('infoTitle').textContent = data.title;
                document.getElementById('infoAuthor').textContent = data.author;
                document.getElementById('infoLang').textContent = data.language;
                document.getElementById('infoChapters').textContent = data.chapters;
                document.getElementById('infoWords').textContent = data.total_words.toLocaleString();
                const list = document.getElementById('chapterList');
                list.innerHTML = data.chapter_list.map(c =>
                    '<div class="chapter-item">' + c.index + '. ' + c.title + '</div>'
                ).join('');
                document.getElementById('bookInfo').style.display = 'block';
            } catch(e) {
                alert('Failed to load book info: ' + e);
            }
        }

        async function startConvert() {
            const file = document.getElementById('filePath').value;
            if (!file) return alert('Please enter file path');

            const body = {
                file: file,
                voice: document.getElementById('voice').value || undefined,
                speed: parseFloat(document.getElementById('speed').value),
                engine: document.getElementById('engine').value,
                format: document.getElementById('format').value,
                output_dir: document.getElementById('outputDir').value || undefined
            };

            try {
                const resp = await fetch('/api/convert', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(body)
                });
                const data = await resp.json();
                if (data.error) return alert(data.error);

                document.getElementById('convertBtn').style.display = 'none';
                document.getElementById('cancelBtn').style.display = 'block';
                document.getElementById('progressSection').style.display = 'block';
                document.getElementById('resultSection').style.display = 'none';
                pollStatus();
            } catch(e) {
                alert('Failed to start: ' + e);
            }
        }

        async function cancelConvert() {
            await fetch('/api/cancel', {method: 'POST'});
            stopPoll();
            document.getElementById('convertBtn').style.display = 'block';
            document.getElementById('cancelBtn').style.display = 'none';
        }

        async function pollStatus() {
            pollInterval = setInterval(async () => {
                try {
                    const resp = await fetch('/api/status');
                    const data = await resp.json();

                    const pct = data.progress || 0;
                    document.getElementById('progressFill').style.width = pct + '%';
                    document.getElementById('progressFill').textContent = pct.toFixed(1) + '%';
                    document.getElementById('statusText').textContent =
                        data.message + ' (Chapter ' + data.current_chapter + '/' + data.total_chapter + ')';

                    if (!data.running) {
                        stopPoll();
                        document.getElementById('convertBtn').style.display = 'block';
                        document.getElementById('cancelBtn').style.display = 'none';

                        const result = document.getElementById('resultSection');
                        result.style.display = 'block';
                        if (data.error) {
                            result.innerHTML = '<div class="error">❌ ' + data.error + '</div>';
                        } else {
                            result.innerHTML = '<div class="success">✅ Conversion completed!<br>Output: ' + data.output_path + '</div>';
                        }
                    }
                } catch(e) { /* ignore */ }
            }, 1000);
        }

        function stopPoll() {
            if (pollInterval) { clearInterval(pollInterval); pollInterval = null; }
        }

        document.getElementById('engine').addEventListener('change', loadVoices);
        loadVoices();
    </script>
</body>
</html>'''


class WebServer:
    """BookForge Web UI Server."""

    def __init__(self, host: str = '0.0.0.0', port: int = 8080):
        self.host = host
        self.port = port
        self._server: Optional[HTTPServer] = None

    def start(self):
        """Start the web server."""
        handler = WebRequestHandler
        self._server = HTTPServer((self.host, self.port), handler)
        print(f"   Server running at http://{self.host}:{self.port}")

        try:
            self._server.serve_forever()
        except KeyboardInterrupt:
            print("\n   Server stopped.")
            self._server.shutdown()
