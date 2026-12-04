# IoT-23 Flow Classification Baseline

A Codex-assisted portfolio implementation inspired by a 2022 IoT botnet-detection project. The project compares a Random Forest classifier with a majority-class baseline to classify IoT network flows as benign or malicious.

## Features

- Binary network traffic classification.
- Random Forest and DummyClassifier comparison.
- Reproducible synthetic data generation.
- Precision, recall and F1-score evaluation.
- Structured logging with five severity levels.
- Automated unit testing with pytest.
- Static code analysis with Ruff.
- Automated Git pre-commit checks.

## Project Structure

```text
iot23-flow-baseline/
├── evaluate.py
├── tests/
│   └── test_evaluate.py
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── .pre-commit-config.yaml
├── .gitignore
├── LICENSE
└── README.md
```

## Prerequisites

- Python 3
- pip
- Git

The project uses scikit-learn as its main external dependency.

## Installation

Clone the repository:

```bash
git clone https://github.com/lucka605/iot23-flow-baseline.git
cd iot23-flow-baseline
```

Create and activate a virtual environment on Linux or WSL:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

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

## Logging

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

Verification result: 10 unit tests passed during local execution.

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
pdoc --docformat google -o docs/reference ./evaluate.py
```

Open `docs/reference/evaluate.html` in a web browser.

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

