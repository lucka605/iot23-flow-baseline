import pytest

from evaluate import demo_capture, read_flows


def test_demo_capture_sample_count():
    samples = list(demo_capture(42))
    assert len(samples) == 500


def test_demo_capture_feature_count():
    samples = list(demo_capture(42))
    assert all(len(features) == 5 for features, _ in samples)


def test_demo_capture_labels():
    samples = list(demo_capture(42))
    assert {label for _, label in samples} == {0, 1}


def test_demo_capture_reproducibility():
    assert list(demo_capture(42)) == list(demo_capture(42))


def test_read_benign_flow(tmp_path):
    file = tmp_path / "capture.log"
    file.write_text(
        "#fields duration orig_bytes resp_bytes orig_pkts resp_pkts label\n"
        "2.5 600 1200 10 20 benign\n",
        encoding="utf-8",
    )

    result = list(read_flows(file, 10))

    assert result == [([2.5, 600, 1200, 10, 20], 0)]


def test_read_malicious_flow(tmp_path):
    file = tmp_path / "capture.log"
    file.write_text(
        "#fields duration orig_bytes resp_bytes orig_pkts resp_pkts label\n"
        "1.5 300 60 5 1 malicious\n",
        encoding="utf-8",
    )

    result = list(read_flows(file, 10))

    assert result == [([1.5, 300, 60, 5, 1], 1)]


def test_missing_value(tmp_path):
    file = tmp_path / "capture.log"
    file.write_text(
        "#fields duration orig_bytes resp_bytes orig_pkts resp_pkts label\n"
        "- 600 1200 10 20 benign\n",
        encoding="utf-8",
    )

    result = list(read_flows(file, 10))

    assert result[0][0][0] == -1.0


def test_invalid_label(tmp_path):
    file = tmp_path / "capture.log"
    file.write_text(
        "#fields duration orig_bytes resp_bytes orig_pkts resp_pkts label\n"
        "2.5 600 1200 10 20 unknown\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="unexpected label"):
        list(read_flows(file, 10))


def test_missing_header(tmp_path):
    file = tmp_path / "capture.log"
    file.write_text(
        "2.5 600 1200 10 20 benign\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="missing #fields header"):
        list(read_flows(file, 10))


def test_read_flows_limit(tmp_path):
    file = tmp_path / "capture.log"
    file.write_text(
        "#fields duration orig_bytes resp_bytes orig_pkts resp_pkts label\n"
        "2.5 600 1200 10 20 benign\n"
        "1.5 300 60 5 1 malicious\n",
        encoding="utf-8",
    )

    result = list(read_flows(file, 1))

    assert len(result) == 1