"""Local demo API for the synthetic IoT-23 baseline."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from time import perf_counter

from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from sklearn.ensemble import RandomForestClassifier

from evaluate import demo_capture

REQUESTS = Counter("iot23_requests_total", "Completed GET requests", ["endpoint", "status"])
DURATION = Histogram("iot23_request_duration_seconds", "GET latency", ["endpoint"])
FLOWS = Counter("iot23_flows_total", "Flows classified", ["prediction"])
for label in ("malicious", "benign"):
    FLOWS.labels(label)


def train():
    """Train once at startup, using the same parameters as the CLI."""
    features, labels = zip(*demo_capture(42))
    return RandomForestClassifier(n_estimators=100, max_depth=12, random_state=42).fit(
        features, labels
    )


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.partition("?")[0]
        endpoint = path if path in ("/health", "/demo", "/metrics") else "unknown"
        start = perf_counter()
        self.status = 500
        try:
            self.dispatch(endpoint)
        finally:
            DURATION.labels(endpoint).observe(perf_counter() - start)
            REQUESTS.labels(endpoint, str(self.status)).inc()

    def dispatch(self, endpoint):
        if endpoint == "/metrics":
            self.send_body(200, generate_latest(), CONTENT_TYPE_LATEST)
        elif endpoint == "/health":
            self.reply(200, {"status": "ok"})
        elif endpoint == "/demo":
            rows, labels = zip(*demo_capture(43))
            predictions = self.server.model.predict(rows)
            malicious = int(predictions.sum())
            FLOWS.labels("malicious").inc(malicious)
            FLOWS.labels("benign").inc(len(rows) - malicious)
            self.reply(200, {
                "data": "synthetic",
                "flows": len(rows),
                "predicted_malicious": malicious,
                "accuracy": float((predictions == labels).mean()),
            })
        else:
            self.reply(404, {"error": "Use /health or /demo"})

    def reply(self, status, data):
        self.send_body(status, json.dumps(data).encode(), "application/json")

    def send_body(self, status, body, content_type):
        self.status = status
        self.send_response(status)
        self.send_header("Content-Type", content_type)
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
