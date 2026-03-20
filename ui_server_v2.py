import json
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

import openviking as ov
from repo_runtime import ensure_runtime_configs

RUNTIME = ensure_runtime_configs()
OPENVIKING_URL = RUNTIME["openviking_url"]
PORT = int(RUNTIME["ui_plus_port"])
HOST = OPENVIKING_URL.split("://", 1)[1].split(":", 1)[0]

HTML = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>OpenViking Query Plus</title>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700&family=Space+Grotesk:wght@500;700&display=swap');

    :root {
      --bg: #f5f4ef;
      --paper: #fffdf8;
      --ink: #1f2623;
      --muted: #67746d;
      --line: #d9d4c8;
      --brand: #0f766e;
      --brand-deep: #115e59;
      --soft: #e9f5f3;
      --warn: #9a3412;
      --shadow: 0 14px 40px rgba(20, 25, 32, 0.12);
      --r: 16px;
    }

    * { box-sizing: border-box; }

    body {
      margin: 0;
      min-height: 100vh;
      font-family: 'Manrope', sans-serif;
      color: var(--ink);
      background:
        radial-gradient(1000px 500px at 100% -20%, #cce8e1 0%, transparent 60%),
        radial-gradient(900px 460px at -10% 110%, #efe3c9 0%, transparent 60%),
        var(--bg);
      padding: 18px;
    }

    .app {
      width: min(1200px, 100%);
      margin: 0 auto;
      background: var(--paper);
      border: 1px solid var(--line);
      border-radius: calc(var(--r) + 6px);
      box-shadow: var(--shadow);
      overflow: hidden;
    }

    .top {
      padding: 22px 22px 14px;
      border-bottom: 1px solid var(--line);
      background: linear-gradient(180deg, rgba(255,255,255,.85), rgba(255,255,255,.45));
    }

    h1 {
      margin: 0;
      font-family: 'Space Grotesk', sans-serif;
      font-size: clamp(24px, 3vw, 34px);
      letter-spacing: -0.02em;
    }

    .subtitle {
      margin: 7px 0 0;
      color: var(--muted);
      font-size: 13px;
    }

    .query-box {
      padding: 16px 22px 12px;
      border-bottom: 1px solid var(--line);
      display: grid;
      gap: 12px;
    }

    textarea {
      width: 100%;
      min-height: 82px;
      border: 1px solid var(--line);
      border-radius: 12px;
      padding: 11px 12px;
      font: inherit;
      font-size: 15px;
      color: var(--ink);
      outline: none;
      resize: vertical;
      background: #fff;
    }

    textarea:focus {
      border-color: var(--brand);
      box-shadow: 0 0 0 3px rgba(15, 118, 110, 0.14);
    }

    .bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      flex-wrap: wrap;
    }

    .left {
      display: flex;
      align-items: center;
      gap: 10px;
      color: var(--muted);
      font-size: 13px;
    }

    select {
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 7px 10px;
      background: #fff;
      font: inherit;
      color: var(--ink);
    }

    .btn {
      border: none;
      border-radius: 12px;
      padding: 9px 15px;
      background: linear-gradient(135deg, var(--brand), var(--brand-deep));
      color: #fff;
      font: inherit;
      font-weight: 700;
      cursor: pointer;
    }

    .btn:disabled { opacity: .65; cursor: not-allowed; }

    .status {
      min-height: 18px;
      color: var(--muted);
      font-size: 13px;
    }

    .status.err { color: #b42318; }
    .status.ok { color: #0f766e; }

    .grid {
      display: grid;
      grid-template-columns: minmax(320px, 430px) 1fr;
      min-height: 520px;
    }

    .results {
      border-right: 1px solid var(--line);
      padding: 14px;
      display: grid;
      gap: 10px;
      align-content: start;
      overflow: auto;
      max-height: 68vh;
    }

    .item {
      border: 1px solid var(--line);
      border-radius: 14px;
      background: #fff;
      padding: 10px;
      cursor: pointer;
    }

    .item:hover { border-color: #b7d8d3; }
    .item.active { border-color: var(--brand); box-shadow: inset 0 0 0 1px var(--brand); }

    .chips {
      display: flex;
      gap: 7px;
      flex-wrap: wrap;
      margin-bottom: 7px;
    }

    .chip {
      font-size: 11px;
      font-weight: 700;
      padding: 3px 7px;
      border-radius: 999px;
      border: 1px solid #cfe5e1;
      background: var(--soft);
      color: #0f4e49;
    }

    .uri {
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 11px;
      color: #35433d;
      border: 1px dashed var(--line);
      border-radius: 9px;
      padding: 7px;
      word-break: break-all;
      background: #faf9f4;
    }

    .abs {
      margin-top: 6px;
      font-size: 13px;
      color: #2e3934;
      line-height: 1.5;
    }

    .viewer {
      padding: 16px 18px;
      overflow: auto;
      max-height: 68vh;
    }

    .viewer-head {
      display: grid;
      gap: 8px;
      margin-bottom: 14px;
      padding-bottom: 10px;
      border-bottom: 1px solid var(--line);
    }

    .viewer-uri {
      font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      font-size: 12px;
      color: #45554e;
      word-break: break-all;
      background: #faf9f4;
      border: 1px dashed var(--line);
      border-radius: 8px;
      padding: 6px 8px;
    }

    .md {
      line-height: 1.7;
      font-size: 15px;
      color: #1f2522;
    }

    .md h1, .md h2, .md h3 { font-family: 'Space Grotesk', sans-serif; margin: 1.2em 0 .4em; }
    .md pre {
      background: #f7f5ef;
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 10px;
      overflow: auto;
      font-size: 13px;
    }
    .md code { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
    .md blockquote {
      margin: 0;
      padding: 6px 12px;
      border-left: 3px solid #b2d7d1;
      background: #f6fbfa;
      color: #31514c;
    }

    .empty {
      border: 1px dashed var(--line);
      border-radius: 12px;
      padding: 16px;
      color: var(--muted);
      text-align: center;
      background: #fffef9;
      font-size: 14px;
    }

    @media (max-width: 980px) {
      .grid { grid-template-columns: 1fr; }
      .results { border-right: none; border-bottom: 1px solid var(--line); max-height: 44vh; }
      .viewer { max-height: 44vh; }
    }
  </style>
</head>
<body>
  <main class="app">
    <section class="top">
      <h1>OpenViking Query Plus</h1>
      <p class="subtitle">查询结果可点击，右侧直接渲染 Markdown 原文。</p>
    </section>

    <section class="query-box">
      <textarea id="q" placeholder="例如：应用如何管理窗口？"></textarea>
      <div class="bar">
        <div class="left">
          <span>TopK</span>
          <select id="topk"><option>3</option><option selected>5</option><option>8</option><option>10</option></select>
          <span id="metrics"></span>
        </div>
        <button id="askBtn" class="btn">查询</button>
      </div>
      <div id="status" class="status"></div>
    </section>

    <section class="grid">
      <div id="results" class="results">
        <div class="empty">等待提问</div>
      </div>
      <div class="viewer">
        <div class="viewer-head">
          <strong>文档预览</strong>
          <div id="viewerUri" class="viewer-uri">尚未选择文档</div>
        </div>
        <article id="md" class="md">
          <div class="empty">点击左侧查询结果，即可查看渲染后的 Markdown 内容</div>
        </article>
      </div>
    </section>
  </main>

  <script src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
  <script>
    const q = document.getElementById('q');
    const topk = document.getElementById('topk');
    const askBtn = document.getElementById('askBtn');
    const statusEl = document.getElementById('status');
    const resultsEl = document.getElementById('results');
    const mdEl = document.getElementById('md');
    const viewerUri = document.getElementById('viewerUri');
    const metrics = document.getElementById('metrics');

    let currentResults = [];
    let activeIndex = -1;

    function esc(s) {
      return (s || '').replace(/[&<>'\"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;',"'":'&#39;'}[c]));
    }

    function setStatus(text, cls='') {
      statusEl.className = 'status ' + cls;
      statusEl.textContent = text;
    }

    function selectItem(i) {
      activeIndex = i;
      const nodes = resultsEl.querySelectorAll('.item');
      nodes.forEach((n, idx) => n.classList.toggle('active', idx === i));
      if (i >= 0) {
        const item = currentResults[i];
        renderMarkdown(item.uri);
      }
    }

    function renderList(items) {
      if (!items.length) {
        resultsEl.innerHTML = '<div class="empty">没有匹配结果</div>';
        mdEl.innerHTML = '<div class="empty">没有可预览文档</div>';
        viewerUri.textContent = '尚未选择文档';
        return;
      }

      resultsEl.innerHTML = items.map((it, idx) => `
        <div class="item" data-idx="${idx}">
          <div class="chips">
            <span class="chip">#${idx + 1}</span>
            <span class="chip">score ${Number(it.score || 0).toFixed(3)}</span>
            <span class="chip">L${it.level ?? ''}</span>
          </div>
          <div class="uri">${esc(it.uri)}</div>
          <div class="abs">${esc((it.abstract || '').slice(0, 160))}</div>
        </div>
      `).join('');

      resultsEl.querySelectorAll('.item').forEach(el => {
        el.addEventListener('click', () => selectItem(Number(el.dataset.idx)));
      });

      selectItem(0);
    }

    async function renderMarkdown(uri) {
      viewerUri.textContent = uri;
      mdEl.innerHTML = '<div class="empty">读取文档中...</div>';
      try {
        const resp = await fetch('/api/read', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({uri})
        });
        const data = await resp.json();
        if (!resp.ok || !data.ok) throw new Error(data.error || '读取失败');

        const markdown = data.content || '';
        mdEl.innerHTML = marked.parse(markdown);
      } catch (err) {
        mdEl.innerHTML = `<div class="empty">${esc(err.message || String(err))}</div>`;
      }
    }

    async function ask() {
      const query = q.value.trim();
      if (!query) {
        setStatus('请输入问题', 'err');
        return;
      }

      askBtn.disabled = true;
      setStatus('查询中...');
      metrics.textContent = '';

      const t0 = performance.now();
      try {
        const resp = await fetch('/api/query', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({query, topk: Number(topk.value)})
        });
        const data = await resp.json();
        const clientSec = ((performance.now() - t0) / 1000).toFixed(2);

        if (!resp.ok || !data.ok) throw new Error(data.error || '查询失败');

        currentResults = data.results || [];
        renderList(currentResults);

        const backendSec = Number(data.backend_elapsed_sec || 0).toFixed(2);
        metrics.textContent = `后端 ${backendSec}s / 页面 ${clientSec}s`;
        setStatus(`完成，返回 ${currentResults.length} 条`, 'ok');
      } catch (err) {
        setStatus(err.message || String(err), 'err');
        resultsEl.innerHTML = '<div class="empty">请求失败，请检查 OpenViking 服务。</div>';
        mdEl.innerHTML = '<div class="empty">无法预览</div>';
      } finally {
        askBtn.disabled = false;
      }
    }

    askBtn.addEventListener('click', ask);
    q.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') ask();
    });
  </script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def _json(self, code: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _html(self, code: int, html: str):
        body = html.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        p = urlparse(self.path)
        if p.path == "/":
            self._html(200, HTML)
            return
        if p.path == "/api/health":
            try:
                c = ov.SyncHTTPClient(url=OPENVIKING_URL, timeout=8.0)
                c.initialize()
                ok = bool(c.health())
                c.close()
                self._json(200, {"ok": ok})
            except Exception as exc:
                self._json(200, {"ok": False, "error": str(exc)})
            return
        self._json(404, {"ok": False, "error": "Not Found"})

    def do_POST(self):
        p = urlparse(self.path)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)
            data = json.loads(raw.decode("utf-8")) if raw else {}
        except Exception:
            self._json(400, {"ok": False, "error": "Invalid JSON"})
            return

        if p.path == "/api/query":
            query = str(data.get("query", "")).strip()
            topk = max(1, min(int(data.get("topk", 5)), 20))
            if not query:
                self._json(400, {"ok": False, "error": "query is required"})
                return

            try:
                t0 = time.perf_counter()
                c = ov.SyncHTTPClient(url=OPENVIKING_URL, timeout=120.0)
                c.initialize()
                r = c.find(query)
                resources = getattr(r, "resources", []) or []
                out = []
                for item in resources[:topk]:
                    out.append(
                        {
                            "score": getattr(item, "score", None),
                            "uri": getattr(item, "uri", ""),
                            "level": getattr(item, "level", ""),
                            "abstract": getattr(item, "abstract", "") or "",
                        }
                    )
                c.close()
                elapsed = time.perf_counter() - t0
                self._json(200, {"ok": True, "results": out, "backend_elapsed_sec": elapsed})
            except Exception as exc:
                self._json(500, {"ok": False, "error": str(exc)})
            return

        if p.path == "/api/read":
            uri = str(data.get("uri", "")).strip()
            if not uri:
                self._json(400, {"ok": False, "error": "uri is required"})
                return
            try:
                c = ov.SyncHTTPClient(url=OPENVIKING_URL, timeout=120.0)
                c.initialize()
                content = c.read(uri)
                c.close()
                if isinstance(content, dict):
                    text = content.get("content", "")
                else:
                    text = str(content)
                self._json(200, {"ok": True, "uri": uri, "content": text})
            except Exception as exc:
                self._json(500, {"ok": False, "error": str(exc)})
            return

        self._json(404, {"ok": False, "error": "Not Found"})


def run():
    server = HTTPServer((HOST, PORT), Handler)
    print(f"UI v2 running at http://{HOST}:{PORT}")
    print(f"Proxying to {OPENVIKING_URL}")
    server.serve_forever()


if __name__ == "__main__":
    run()
