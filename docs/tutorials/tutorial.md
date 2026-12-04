# Tutorial: Your First IoT Network Flow Classification

## Introduction

In this tutorial, you will run your first IoT network flow classification experiment using synthetic data. You will compare two machine learning models and learn how to interpret their results.

No IoT hardware or external dataset is required.

## Step 1: Download the project

Open a Linux or WSL terminal and run:

```bash
git clone https://github.com/lucka605/iot23-flow-baseline.git
cd iot23-flow-baseline
```

You now have a local copy of the project.

## Step 2: Prepare the environment

Create and activate a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

Your environment is now ready to run the classification experiment.

## Step 3: Run your first experiment

Execute:

```bash
python evaluate.py
```

The application generates 500 synthetic training samples and 500 synthetic testing samples.

Each sample contains five network flow features and a binary classification label:

- 0: Benign traffic.
- 1: Malicious traffic.

## Step 4: Observe the logging messages

During execution, observe the messages displayed in the terminal.

You should see messages indicating that:

- The classification process has started.
- Synthetic data is being used.
- Training and testing samples have been prepared.
- Both classifiers are trained.
- The evaluation has completed.

These messages help you follow the execution of the application.

## Step 5: Compare the classifiers

The application displays classification reports for two models:

- DummyClassifier: A baseline that predicts the most frequent training class.
- RandomForestClassifier: A machine learning model that learns patterns from the training features.

Observe the precision, recall and F1-score of each classifier.

Precision indicates how many predictions for a class are correct. Recall indicates how many actual samples of that class are detected. F1-score combines precision and recall.

Compare the reports and identify which classifier performs better on the synthetic test data.

## Step 6: Run your first automated tests

Install the development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run the unit tests:

```bash
python -m pytest -v
```

You should see ten collected tests. A successful execution reports ten passed tests.

These tests verify synthetic data generation, flow parsing, missing values, invalid input and record limits.

## Step 7: Check the source code quality

Run Ruff:

```bash
ruff check .
```

If the source code satisfies the configured linting rules, Ruff reports:

```text
All checks passed!
```

## Congratulations

You have completed your first IoT network flow classification experiment.

You have learned how to prepare the environment, execute the application, observe logging messages, compare classification models, run unit tests and perform static code analysis.

Remember that this experiment uses synthetic data. Its results are not a measured benchmark on the real IoT-23 dataset.

For further information, consult the project README and the generated API reference documentation.