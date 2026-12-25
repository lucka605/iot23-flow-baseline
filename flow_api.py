"""Local demo API for the synthetic IoT-23 baseline."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from sklearn.ensemble import RandomForestClassifier

from evaluate import demo_capture


def train():
    """Train once at startup, using the same parameters as the CLI."""
    features, labels = zip(*demo_capture(42))
    return RandomForestClassifier(n_estimators=100, max_depth=12, random_state=42).fit(
        features, labels
    )


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.reply(200, {"status": "ok"})
        elif self.path == "/demo":
            rows, labels = zip(*demo_capture(43))
            predictions = self.server.model.predict(rows)
            self.reply(200, {
                "data": "synthetic",
                "flows": len(rows),
                "predicted_malicious": int(predictions.sum()),
                "accuracy": float((predictions == labels).mean()),
            })
        else:
            self.reply(404, {"error": "Use /health or /demo"})

    def reply(self, status, data):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def make_server(address):
    server = HTTPServer(address, Handler)
    server.model = train()
    return server


if __name__ == "__main__":
    with make_server(("0.0.0.0", 8000)) as app:
        app.serve_forever()
