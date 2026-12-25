import json
import unittest
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen

from flow_api import make_server


class ApiTest(unittest.TestCase):
    def setUp(self):
        server = make_server(("127.0.0.1", 0))
        self.addCleanup(server.server_close)
        worker = Thread(target=server.serve_forever, args=(0.05,))
        worker.start()
        self.addCleanup(worker.join)
        self.addCleanup(server.shutdown)
        self.url = f"http://127.0.0.1:{server.server_port}"

    def get(self, path):
        with urlopen(self.url + path, timeout=5) as response:
            return json.load(response)

    def test_health(self):
        self.assertEqual(self.get("/health"), {"status": "ok"})

    def test_demo(self):
        result = self.get("/demo")
        self.assertEqual(result["data"], "synthetic")
        self.assertEqual(result["flows"], 500)
        self.assertTrue(0 <= result["predicted_malicious"] <= 500)
        self.assertTrue(0 <= result["accuracy"] <= 1)

    def test_unknown(self):
        with self.assertRaises(HTTPError) as error:
            self.get("/unknown")
        self.assertEqual(error.exception.code, 404)
        error.exception.close()

    def test_metrics(self):
        from prometheus_client.parser import text_string_to_metric_families

        def metrics():
            with urlopen(self.url + "/metrics", timeout=5) as response:
                self.assertIn("text/plain", response.headers["Content-Type"])
                families = text_string_to_metric_families(response.read().decode())
                return {(s.name, tuple(sorted(s.labels.items()))): s.value
                        for family in families for s in family.samples}

        before = metrics()
        result = self.get("/demo?sample=1")
        after = metrics()

        def increase(name, **labels):
            key = (name, tuple(sorted(labels.items())))
            return after[key] - before.get(key, 0)

        self.assertEqual(increase("iot23_requests_total", endpoint="/demo", status="200"), 1)
        self.assertEqual(increase("iot23_request_duration_seconds_count", endpoint="/demo"), 1)
        self.assertEqual(increase("iot23_flows_total", prediction="malicious"),
                         result["predicted_malicious"])
        self.assertEqual(increase("iot23_flows_total", prediction="benign"),
                         result["flows"] - result["predicted_malicious"])

    def test_json_logs(self):
        from contextlib import redirect_stderr, redirect_stdout
        from io import StringIO

        output = StringIO()
        ids = []
        with redirect_stdout(output), redirect_stderr(output):
            for path in ("/demo?token=private-test-value", "/health"):
                with urlopen(self.url + path, timeout=5) as response:
                    ids.append(response.headers["X-Trace-ID"])
                    response.read()
        self.assertNotEqual(ids[0], ids[1])
        self.assertNotIn("private-test-value", output.getvalue())
        lines = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual([line["trace_id"] for line in lines], [ids[0]] * 2 + [ids[1]] * 2)
        for line in lines:
            for field in ("timestamp", "level", "message", "trace_id"):
                self.assertTrue(line[field])
