#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# 強制使用非 GUI 的 Matplotlib 後端，避免在背景執行緒觸發 macOS 視窗限制
import matplotlib
matplotlib.use('Agg')

import os
import uuid
import json
import queue
import threading
from pathlib import Path
from typing import Dict, Any

from flask import Flask, request, render_template, Response, send_from_directory, jsonify

from system import VirtualAnchorSystem


app = Flask(__name__)

# 任務狀態管理（簡易 in-memory）
task_events: Dict[str, queue.Queue] = {}
task_done: Dict[str, bool] = {}

# 系統實例（避免重複載入模型）；只在 werkzeug 子進程中初始化
system_instance = None
if os.environ.get("WERKZEUG_RUN_MAIN") == "true":
    system_instance = VirtualAnchorSystem()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/generate", methods=["POST"])
def api_generate():
    data = request.get_json(silent=True) or request.form
    stock_name = (data.get("stock_name") or "").strip()
    stock_symbol = (data.get("stock_symbol") or "").strip() or None
    if not stock_name:
        return jsonify({"error": "股票名稱不能為空"}), 400

    task_id = uuid.uuid4().hex
    task_events[task_id] = queue.Queue()
    task_done[task_id] = False

    def on_event(evt: Dict[str, Any]):
        try:
            task_events[task_id].put(evt)
        except Exception:
            pass

    def worker():
        try:
            # 懶初始化（若非 debug 子進程也能正常運行）
            global system_instance
            if system_instance is None:
                system_instance = VirtualAnchorSystem()
            system_instance.run_pipeline_streaming(stock_name, stock_symbol, on_event)
        finally:
            task_done[task_id] = True

    threading.Thread(target=worker, daemon=True).start()
    return jsonify({"task_id": task_id})


@app.route("/api/stream/<task_id>")
def api_stream(task_id: str):
    if task_id not in task_events:
        return "", 404

    def event_stream():
        q = task_events[task_id]
        # 先推送已連線訊息
        yield f"data: {json.dumps({'type':'status','message':'已連線，等待處理...'})}\n\n"
        while True:
            try:
                evt = q.get(timeout=0.5)
                yield f"data: {json.dumps(evt, ensure_ascii=False)}\n\n"
                if evt.get("type") in ("completed", "error"):
                    break
            except queue.Empty:
                if task_done.get(task_id):
                    break
                continue

    return Response(event_stream(), mimetype="text/event-stream")


# 對應影片靜態檔案（映射 Unity 的輸出資料夾）
VIDEOS_DIR = Path(__file__).parent / "ttt/Assets/Recordings"


@app.route("/static/videos/<path:filename>")
def serve_video(filename: str):
    return send_from_directory(VIDEOS_DIR, filename, as_attachment=False)


if __name__ == "__main__":
    # 允許透過環境變數設定主機與埠
    host = os.getenv("FLASK_HOST", "127.0.0.1")
    port = int(os.getenv("FLASK_PORT", "5000"))
    app.run(host=host, port=port, debug=True, threaded=True)


