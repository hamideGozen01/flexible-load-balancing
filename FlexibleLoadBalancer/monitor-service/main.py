from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from datetime import datetime, timezone, timedelta
from collections import defaultdict

app = FastAPI()

logs = []
worker_counts = defaultdict(int)

class LogEntry(BaseModel):
    worker: str
    client_ip: str

@app.post("/log")
def add_log(entry: LogEntry):
    log = {
        "worker": entry.worker,
        "client_ip": entry.client_ip,
        "time": datetime.now(timezone(timedelta(hours=3))).strftime("%H:%M:%S")
    }
    logs.append(log)
    worker_counts[entry.worker] += 1
    return {"status": "ok"}

@app.get("/stats")
def get_stats():
    return {
        "total_requests": len(logs),
        "distribution": dict(worker_counts),
        "recent_logs": logs[-10:]
    }

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    rows = ""
    for log in reversed(logs[-20:]):
        rows += f"<tr><td>{log['time']}</td><td>{log['worker'][:12]}</td><td>{log['client_ip']}</td></tr>"

    dist_rows = ""
    total = len(logs)
    for worker, count in worker_counts.items():
        percent = round((count / total) * 100) if total > 0 else 0
        dist_rows += f"""
        <tr>
            <td>{worker[:12]}</td>
            <td>{count}</td>
            <td>
                <div style="background:#e0e0e0;border-radius:4px;height:20px;width:200px">
                    <div style="background:#4CAF50;height:20px;width:{percent*2}px;border-radius:4px"></div>
                </div>
            </td>
            <td>{percent}%</td>
        </tr>"""

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Load Balancer Dashboard</title>
        <meta http-equiv="refresh" content="2">
        <style>
            body {{ font-family: Arial; margin: 30px; background: #f5f5f5; }}
            h1 {{ color: #333; }}
            .card {{ background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            .total {{ font-size: 48px; font-weight: bold; color: #4CAF50; }}
            table {{ width: 100%; border-collapse: collapse; }}
            th {{ background: #333; color: white; padding: 10px; text-align: left; }}
            td {{ padding: 8px 10px; border-bottom: 1px solid #eee; }}
            tr:hover {{ background: #f9f9f9; }}
        </style>
    </head>
    <body>
        <h1>🔀 Flexible Load Balancer Dashboard</h1>

        <div class="card">
            <h2>Toplam İstek</h2>
            <div class="total">{total}</div>
            <p style="color:#888">Sayfa her 2 saniyede otomatik yenilenir</p>
        </div>

        <div class="card">
            <h2>Worker Dağılımı</h2>
            <table>
                <tr><th>Worker ID</th><th>İstek Sayısı</th><th>Yük</th><th>Oran</th></tr>
                {dist_rows}
            </table>
        </div>

        <div class="card">
            <h2>Son 20 İstek</h2>
            <table>
                <tr><th>Saat</th><th>Worker ID</th><th>Client IP</th></tr>
                {rows}
            </table>
        </div>
    </body>
    </html>
    """
    return html