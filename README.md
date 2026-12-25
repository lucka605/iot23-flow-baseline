# IoT-23 Flow Classification Baseline

[Web API](#http-api) · [Python reference](https://lucka605.github.io/iot23-flow-baseline/) · [Release v1.1.0](https://github.com/lucka605/iot23-flow-baseline/releases/tag/v1.1.0) · [TFSD 6 report](TODO6_REPORT.md)

This Codex-assisted project compares a Random Forest with a majority-class baseline on network flows. The command-line tool can evaluate labeled IoT-23 captures. The HTTP demo runs a reproducible experiment on synthetic data.

## Run with Docker Compose

Install Git and Docker with the Compose v2 plugin, or start Docker Desktop with WSL integration. Keep local TCP port 8080 free. The first build needs internet access to download images and Python dependencies. No local Python installation, credentials, dataset or environment file is required for this demo.

In terminal A, clone the branch containing the documentation workflow and start both services.

```bash
git clone --branch master https://github.com/lucka605/iot23-flow-baseline.git
cd iot23-flow-baseline
docker compose up
```

If you already have the repository, run the last command from its root. Use `docker compose up --build` after changing the application or its dependencies.

In terminal B, open the same project directory. Wait for `app` to become healthy and `gateway` to start.

```bash
docker compose ps
curl -i http://127.0.0.1:8080/health
curl -i http://127.0.0.1:8080/demo
curl -i http://127.0.0.1:8080/unknown
docker compose logs --tail 20 gateway app
```

Stop the demo and remove its containers and network with `docker compose down`. If startup fails, check `docker compose logs app` first. The gateway waits for the application health check.

### How requests reach the model

| Service | Role | Connection |
| --- | --- | --- |
| `gateway` | Nginx reads [nginx.conf](nginx.conf) through a read-only mount. | Accepts requests on the host at `127.0.0.1:8080` and forwards them to `app:8000`. |
| `app` | [flow_api.py](flow_api.py) trains the model once at startup and serves JSON. | Listens on port 8000 inside the Compose network. The host accesses it through Nginx. |

Compose resolves the name `app` on its default network. The [health check](docker-compose.yml) runs inside the application container every five seconds. The [Dockerfile](Dockerfile) installs the runtime dependencies before copying the Python modules and starts the server as an unprivileged user.

## HTTP API

| Request | Expected status | Response |
| --- | --- | --- |
| `GET /health` | 200 | `{"status": "ok"}` |
| `GET /demo` | 200 | Number of flows, predicted malicious flows and accuracy |
| `GET /unknown` | 404 | `{"error": "Use /health or /demo"}` |

Example from the local Compose demonstration

```json
{"data": "synthetic", "flows": 500, "predicted_malicious": 306, "accuracy": 0.768}
```

The model trains on seed 42 and evaluates seed 43. The count 306 describes predictions. Accuracy measures agreement with the synthetic labels across all 500 flows. These values illustrate a smoke test and may vary with dependency versions.

## Continuous integration and delivery

The [GitHub Actions workflow](https://github.com/lucka605/iot23-flow-baseline/blob/master/.github/workflows/ci.yml) runs on pushes and pull requests.

| Event | Automated steps |
| --- | --- |
| Push or pull request | Compile the modules, package the app and run pytest on Python 3.11, 3.12 and 3.13. Run Ruff as a separate job. |
| New tag pushed after the workflow is in place | After all checks pass, publish one application ZIP and three JUnit XML reports. Generate release notes from commits since the previous reachable tag. |
| Push to `master` | After checks pass, generate the two-module reference with pdoc and deploy it to [GitHub Pages](https://lucka605.github.io/iot23-flow-baseline/). |

Each successful matrix job saves `dist/iot23-app.zip` and `test-results.xml` in a separate artifact. The release takes the application archive from the Python 3.12 job and identifies each report by Python version. See [workflow runs](https://github.com/lucka605/iot23-flow-baseline/actions) and the [v1.1.0 changes](https://github.com/lucka605/iot23-flow-baseline/compare/v1.0.0...v1.1.0).

## Project files

| Path | Purpose |
| --- | --- |
| `evaluate.py`, `flow_api.py` | CLI evaluation and HTTP demo |
| `tests/` | Flow parsing, synthetic data and HTTP tests |
| `requirements.txt`, `requirements-dev.txt` | Runtime and development dependencies |
| `pyproject.toml`, `.pre-commit-config.yaml` | Ruff settings and Git hooks |
| `Dockerfile`, `.dockerignore`, `docker-compose.yml`, `nginx.conf` | Local deployment |
| `.github/workflows/ci.yml` | Build, test, analysis, releases and documentation |

## Local Python setup

For the CLI or development, install Git, Python 3.11–3.13 and pip. From the repository root, create a virtual environment on Linux or WSL.

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Command-line usage

Run the synthetic demonstration:

```bash
python evaluate.py
```

The default run generates 500 training samples and 500 testing samples using fixed random seeds.

### Real Dataset Evaluation

Download labeled connection logs from distinct scenarios in the [official IoT-23 dataset](https://www.stratosphereips.org/datasets-iot23).

```bash
python evaluate.py --train data/train-a/conn.log.labeled data/train-b/conn.log.labeled --test data/test-a/conn.log.labeled data/test-b/conn.log.labeled
```

Use different capture scenarios for training and testing. Both classes must appear in each split.

The default limit is 20,000 records per capture. Adjust it using `--limit`.

## Network Features

| Feature | Description |
|---|---|
| duration | Connection duration |
| orig_bytes | Bytes sent by the originator |
| resp_bytes | Bytes sent by the responder |
| orig_pkts | Packets sent by the originator |
| resp_pkts | Packets sent by the responder |

Missing numeric values are encoded as -1.

## Development Setup

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

## Static Code Analysis

Ruff detects code quality issues without executing the application.

```bash
ruff check . --config pyproject.toml
```

The configuration is defined in `pyproject.toml` using E, F, I and C4 linting rules.

Two C401 issues were identified and manually corrected. All Ruff checks passed after the corrections.

## Pre-commit Hooks

Install the Git hook:

```bash
pre-commit install
```

Run the checks manually:

```bash
pre-commit run --all-files
```

The configuration is defined in `.pre-commit-config.yaml`.

A commit containing an unused import was successfully blocked during local verification.

## CLI logging

The application uses Python's standard logging module.

| Level | Purpose |
|---|---|
| DEBUG | Capture paths, sample counts and prediction details |
| INFO | Application and model training progress |
| WARNING | Synthetic data evaluation |
| ERROR | Invalid arguments and data loading failures |
| CRITICAL | Missing classes that prevent evaluation |

The logging configuration includes timestamps, severity levels and descriptive messages.

## Unit Testing

The project uses pytest to verify:

- Synthetic data generation.
- Reproducibility.
- Feature counts and class labels.
- Benign and malicious flow parsing.
- Missing numeric values.
- Invalid labels and missing headers.
- Record limits.

Run the tests:

```bash
python -m pytest -v
```

The suite includes 10 evaluation tests and 3 HTTP tests covering `/health`, `/demo` and an unknown route.

## Limitations

The default demonstration uses synthetic data and does not represent a measured IoT-23 benchmark.

Features summarize completed network connections. The historical three-packet F1 figure requires packet-prefix features and a documented evaluation protocol.

When reporting real dataset results, document scenario IDs, row limits and class supports. The time-ordered row cap may skew class coverage.

This implementation is an experimental classification baseline, not a production-ready intrusion detection system.

## Contributing

Contributions and bug reports are welcome through GitHub Issues and Pull Requests.

Before submitting changes, run:

```bash
ruff check .
python -m pytest -v
pre-commit run --all-files
```

## Reference Documentation

The API reference is generated from Python docstrings
using pdoc.

### Installation

```bash
python -m pip install -r requirements-dev.txt
```

### Generate documentation

```bash
python -m pdoc --docformat google -o site evaluate flow_api
```

Open `site/index.html` in a web browser.

The reference documentation describes the functions,
arguments, yielded values and possible exceptions.

## License

This project is licensed under the MIT License.

See the [LICENSE](LICENSE) file for details.

## Tutorial

Follow the [Getting Started Tutorial](docs/tutorials/tutorial.md).

## Author

Luqman DEEB

[GitHub Profile](https://github.com/lucka605)
