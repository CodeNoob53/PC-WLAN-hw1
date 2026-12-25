import json
from http.server import BaseHTTPRequestHandler, HTTPServer

stocks = [{"id": 1, "ticker": "AAPL", "price": 190}]


class Handler(BaseHTTPRequestHandler):
    def send_json(self, code, data, headers=None):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != "/stocks":
            return self.send_json(404, {"error": "not found"})
        self.send_json(200, stocks)

    def do_POST(self):
        if self.path != "/stocks":
            return self.send_json(404, {"error": "not found"})
        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length))
            stock = {"id": len(stocks) + 1, "ticker": data["ticker"], "price": data["price"]}
        except (ValueError, KeyError, TypeError):
            return self.send_json(400, {"error": "ticker and price are required"})
        stocks.append(stock)
        self.send_json(201, stock, {"Location": f"/stocks/{stock['id']}"})


HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
