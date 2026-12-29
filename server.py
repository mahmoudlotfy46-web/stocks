"""خادم الويب الاحترافي للبورصة المصرية - يدعم شارتات TradingView وجلب البيانات الحقيقية من ohlcv.csv"""
import csv, json, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAIN = ROOT / "ohlcv.csv"
PORT = 8888

def get_tickers_list():
    if not MAIN.exists():
        return ["COMI", "ESRS", "HRHO"]
    with MAIN.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        tickers = sorted(list({r["ticker"] for r in reader}))
    return tickers[:50] # أول 50 سهم كعينة سريعة

def get_ticker_candles(ticker):
    if not MAIN.exists():
        return []
    candles = []
    with MAIN.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            if r["ticker"].upper() == ticker.upper():
                try:
                    candles.append({
                        "time": r["date"][:10],
                        "open": float(r["open"]),
                        "high": float(r["high"]),
                        "low": float(r["low"]),
                        "close": float(r["close"])
                    })
                except ValueError:
                    continue
    return sorted(candles, key=lambda x: x["time"])

class ProServerHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            html_path = ROOT / "templates" / "index.html"
            content = html_path.read_text(encoding="utf-8") if html_path.exists() else "<h1>404</h1>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(content.encode("utf-8"))
        elif self.path.startswith("/api/tickers"):
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(get_tickers_list()).encode("utf-8"))
        elif self.path.startswith("/api/candles/"):
            ticker = self.path.split("/")[-1]
            data = get_ticker_candles(ticker)
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(data).encode("utf-8"))
        else:
            self.send_error(404)

    def log_message(self, *args):
        pass

if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), ProServerHandler)
    print(f"EGX Pro Server running at http://127.0.0.1:{PORT}")
    webbrowser.open(f"http://127.0.0.1:{PORT}")
    server.serve_forever()
