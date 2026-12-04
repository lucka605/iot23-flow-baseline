# IoT-23 Flow Classification Baseline

A Codex-assisted portfolio implementation inspired by a 2022 IoT botnet-detection project. It compares a random forest with a majority-class baseline using five Zeek connection features and reports per-class precision, recall and F1.

## Run locally

```bash
python -m pip install -r requirements.txt
python evaluate.py
```

The default run uses seeded synthetic data to check that the pipeline runs. For a dataset evaluation, download labeled connection logs from distinct scenarios in the [official IoT-23 dataset](https://www.stratosphereips.org/datasets-iot23) and run:

```bash
python evaluate.py --train data/train-a/conn.log.labeled data/train-b/conn.log.labeled --test data/test-a/conn.log.labeled data/test-b/conn.log.labeled
```

Use different capture scenarios in each split and ensure both classes appear in each split. The default reads the first 20,000 records per capture. Adjust with `--limit` and document the scenario IDs, row caps and class supports when reporting results. The time-ordered row cap can skew class coverage. Missing numeric values are encoded as -1.

Features summarize completed connections. The historical three-packet F1 figure requires packet-prefix features and a documented evaluation protocol. This implementation has no measured IoT-23 benchmark yet.

## Static Code Analysis

This project uses Ruff for static code analysis to detect code quality issues without executing the program.

### Installation

```bash
python -m pip install ruff
```

### Usage

```bash
ruff check . --config pyproject.toml
```

The configuration is defined in `pyproject.toml` using E, F, I and C4 linting rules.

Two C401 issues were identified and manually corrected. After the corrections, all Ruff checks passed.

## Pre-commit Hooks

Ruff runs automatically before each Git commit.

### Installation

```bash
python -m pip install pre-commit
pre-commit install
```

### Run checks manually

```bash
pre-commit run --all-files
```

The configuration is defined in `.pre-commit-config.yaml`.
A commit containing an unused import was successfully
blocked by the hook.