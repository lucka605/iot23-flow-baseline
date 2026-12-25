"""Local demo API for the synthetic IoT-23 baseline."""
import json
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from time import perf_counter
from uuid import uuid4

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
    def handle_one_request(self):
        self.trace_id = uuid4().hex
        self.endpoint = "unknown"
        self.status = 500
        self.started = False
        self.headers_sent = False
        start = perf_counter()
        try:
            super().handle_one_request()
        except (ConnectionError, TimeoutError):
            self.event("Connection interrupted", "WARNING")
        except Exception as exc:
            self.event("Request failed", "ERROR", error_type=type(exc).__name__)
            if not self.headers_sent:
                try:
                    self.reply(500, {"error": "Internal server error"})
                except OSError:
                    self.close_connection = True
        finally:
            if self.started:
                level = "WARNING" if self.status >= 400 else "INFO"
                if self.status >= 500:
                    level = "ERROR"
                self.event("Request finished", level, status=self.status,
                           duration_ms=round((perf_counter() - start) * 1000, 3))

    def event(self, message, level="INFO", **fields):
        print(json.dumps({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": level,
            "message": message,
            "trace_id": self.trace_id,
            "endpoint": self.endpoint,
            **fields,
        }), flush=True)

    def parse_request(self):
        if not super().parse_request():
            return False
        path = self.path.partition("?")[0]
        if path in ("/health", "/demo", "/metrics"):
            self.endpoint = path
        self.started = True
        self.event("Request started")
        return True

    def log_message(self, format, *args):
        # Never print raw URLs, headers or client-provided text.
        pass

    def send_response(self, code, message=None):
        self.status = int(code)
        super().send_response(code, message)
        self.send_header("X-Trace-ID", self.trace_id)

    def end_headers(self):
        self.headers_sent = True
        super().end_headers()

    def do_GET(self):
        endpoint = self.endpoint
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
