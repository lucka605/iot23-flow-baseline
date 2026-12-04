"""IoT-23 network flow classification baseline.

Compare a majority-class baseline with a Random Forest
classifier using real or synthetic network flow data.
"""

import argparse
import logging
from pathlib import Path
from random import Random

from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report

logger = logging.getLogger(__name__)

FIELDS = ("duration", "orig_bytes", "resp_bytes", "orig_pkts", "resp_pkts")
"""Network flow features used for classification."""


def read_flows(path, limit):
    """Read labeled network flows from a capture file.

    Args:
        path: Path to the labeled connection log.
        limit: Maximum number of records to read.

    Yields:
        A tuple containing five numeric features and
        a binary label (0 for benign, 1 for malicious).
        Missing numeric values are represented by -1.0.

    Raises:
        ValueError: If the header or label is invalid,
            or a numeric value cannot be converted.
        OSError: If the file cannot be opened or read.
        KeyError: If a required feature is missing.
    """
    logger.debug("Reading capture %s with limit %d", path, limit)

    with path.open(encoding="utf-8") as stream:
        fields = None
        count = 0

        for line in stream:
            if line.startswith("#fields"):
                fields = line.split()[1:]

            elif line.strip() and not line.startswith("#"):
                if fields is None:
                    raise ValueError(f"{path}: missing #fields header")

                row = dict(zip(fields, line.split()))
                label = row.get("label", "").lower()

                if label not in {"benign", "malicious"}:
                    raise ValueError(f"{path}: unexpected label {label!r}")

                values = [
                    float(row[key]) if row[key] != "-" else -1.0
                    for key in FIELDS
                ]

                yield values, int(label == "malicious")
                count += 1

                if count >= limit:
                    break


def demo_capture(seed):
    """Generate 500 synthetic network flow samples.

    Args:
        seed: Random seed used for reproducibility.

    Yields:
        A tuple containing five synthetic network
        features and a binary classification label.

    Notes:
        Synthetic data is intended for demonstration
        and testing, not real IoT-23 benchmarking.
    """
    rng = Random(seed)

    for _ in range(500):
        label = rng.randrange(2)
        origin = rng.randrange(1, 30)
        reply = rng.randrange(1, 20 if label else 50)

        yield [
            rng.uniform(0, 10),
            origin * 60,
            reply * 60,
            origin,
            reply,
        ], label


def main():
    """Run the IoT flow classification evaluation.

    Parse command-line arguments, load real or synthetic
    data, validate the datasets, train both classifiers
    and report their classification metrics.

    The evaluation compares a majority-class baseline
    with a Random Forest classifier.

    Raises:
        SystemExit: If command-line arguments or
            datasets fail validation.
    """
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )

    parser = argparse.ArgumentParser(
        description="Evaluate a binary IoT flow classifier."
    )

    parser.add_argument("--train", nargs="+", type=Path)
    parser.add_argument("--test", nargs="+", type=Path)
    parser.add_argument(
        "--limit",
        type=int,
        default=20000,
        help="Maximum rows per capture",
    )

    args = parser.parse_args()

    logger.info("Starting IoT flow classification")

    if args.limit < 1:
        logger.error("Invalid capture limit: %d", args.limit)
        parser.error("--limit must be positive")

    if bool(args.train) != bool(args.test):
        logger.error("Training and testing files must be provided together")
        parser.error("provide both --train and --test, or omit both for the synthetic demo")

    if args.train:
        if {path.resolve() for path in args.train} & {
            path.resolve() for path in args.test
        }:
            logger.error("Training and testing files overlap")
            parser.error("training and test files must come from different captures")

        try:
            train = [
                row for path in args.train
                for row in read_flows(path, args.limit)
            ]

            test = [
                row for path in args.test
                for row in read_flows(path, args.limit)
            ]

        except (OSError, ValueError, KeyError) as exc:
            logger.error("Failed to load capture data: %s", exc)
            parser.error(str(exc))

        logger.info("IoT-23 capture data loaded successfully")
        print("IoT-23 flow evaluation")

    else:
        logger.warning(
            "Using synthetic data; results are not a real IoT-23 benchmark"
        )

        train, test = list(demo_capture(42)), list(demo_capture(43))
        print("Synthetic smoke test")

    if any({label for _, label in split} != {0, 1} for split in (train, test)):
        logger.critical("Cannot evaluate classifier: a required class is missing")
        parser.error("each split must contain both benign and malicious flows")

    train_x, train_y = zip(*train)
    test_x, test_y = zip(*test)

    logger.debug("Training samples: %d", len(train_x))
    logger.debug("Testing samples: %d", len(test_x))

    for model in (
        DummyClassifier(strategy="most_frequent"),
        RandomForestClassifier(
            n_estimators=100,
            max_depth=12,
            random_state=42,
        ),
    ):
        model_name = type(model).__name__

        logger.info("Training model: %s", model_name)

        model.fit(train_x, train_y)

        logger.info("Training completed: %s", model_name)

        predictions = model.predict(test_x)

        logger.debug(
            "Model %s generated %d predictions",
            model_name,
            len(predictions),
        )

        print(model_name)

        print(
            classification_report(
                test_y,
                predictions,
                labels=[0, 1],
                target_names=["benign", "malicious"],
                zero_division=0,
            )
        )

    logger.info("IoT flow classification completed successfully")


if __name__ == "__main__":
    main()