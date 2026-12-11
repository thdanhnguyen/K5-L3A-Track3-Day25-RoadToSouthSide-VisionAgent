"""Data Lead edge cases; no endpoint calls or submitted artifacts are generated."""
from pathlib import Path

import pytest

from lab25.geometry import box_errors, iou, prediction_errors, wilson_ci
from lab25.probe import convert_with, infer_convention
from run_lab import load_converter


@pytest.mark.parametrize("box", [
    [0, 0, 20, 100],       # area equals the excluded lower bound
    [0, 0, 1000, 900],     # area equals the excluded upper bound
    [0, 0, float("nan"), 500],
    [0, 0, 500, float("inf")],
    [False, 0, 500, 500],
    "0,0,500,500",
])
def test_invalid_gold_boxes(box):
    assert box_errors(box)


@pytest.mark.parametrize("scale", ["norm1000", "relative01", "absolute_pixels"])
@pytest.mark.parametrize("order", ["xyxy", "yxyx"])
def test_converter_and_probe_on_rectangular_images(scale, order):
    # Unequal width/height makes a wrong scale or axis swap observable.
    gold = [100, 200, 400, 600]
    raw = {"norm1000": gold, "relative01": [0.1, 0.2, 0.4, 0.6],
           "absolute_pixels": [80, 80, 320, 240]}[scale]
    if order == "yxyx":
        raw = [raw[1], raw[0], raw[3], raw[2]]
    converter = load_converter(Path(__file__).resolve().parents[1] / "submission")
    # Test declarations are local to this loaded module; the submitted file stays unset.
    converter.INFERRED_SCALE, converter.INFERRED_ORDER = scale, order
    assert converter.to_standard_box(raw, 800, 400) == pytest.approx(gold)
    assert converter.to_standard_box([raw[2], raw[3], raw[0], raw[1]], 800, 400) == pytest.approx(gold)
    result = infer_convention([{"raw_box": raw, "gold_box_norm1000": gold,
                                "img_w": 800, "img_h": 400}])
    assert (result["inferred_scale"], result["inferred_order"]) == (scale, order)


@pytest.mark.parametrize("dimensions", [(0, 400), (800, -1), (float("inf"), 400)])
def test_absolute_coordinates_require_valid_dimensions(dimensions):
    with pytest.raises(ValueError):
        convert_with([80, 80, 320, 240], *dimensions, "absolute_pixels", "xyxy")


def test_ties_prefer_declared_hypothesis_order():
    result = infer_convention([{"raw_box": [100, 100, 400, 400],
                                "gold_box_norm1000": [100, 100, 400, 400],
                                "img_w": 1000, "img_h": 1000}])
    assert (result["inferred_scale"], result["inferred_order"]) == ("norm1000", "xyxy")
    assert len(result["hypotheses"]) == 6


@pytest.mark.parametrize("latency", [True, "100", float("nan"), float("inf"), -1])
def test_prediction_rejects_invalid_latency(latency):
    pred = {"image_id": "sample", "category": "damage", "model_name": "test",
            "decision": "ABSTAIN", "abstain": True, "abstain_reason": "BLURRY",
            "box_norm1000": None, "latency_ms": latency}
    assert prediction_errors(pred)


def test_geometry_does_not_apply_gold_area_gate_to_iou():
    assert iou([0, 0, 1, 1], [0, 0, 1, 1]) == 1.0
    assert iou([100, 100, 0, 0], [0, 0, 100, 100]) == 0.0


def test_wilson_bounds_and_complement_symmetry():
    for n in (1, 3, 20):
        for k in range(n + 1):
            lo, hi = wilson_ci(k, n)
            other_lo, other_hi = wilson_ci(n - k, n)
            assert 0 <= lo <= hi <= 1
            assert lo == pytest.approx(1 - other_hi)
            assert hi == pytest.approx(1 - other_lo)


def test_converter_requires_measured_convention(monkeypatch):
    converter = load_converter(Path(__file__).resolve().parents[1] / "submission")
    monkeypatch.setattr(converter, "INFERRED_SCALE", None)
    monkeypatch.setattr(converter, "INFERRED_ORDER", None)
    with pytest.raises(ValueError, match="real convention probe"):
        converter.to_standard_box([100, 200, 400, 600], 800, 400)


def test_probe_uses_processed_dimensions_and_writes_results(tmp_path):
    """Offline integration only; fake responses stay in pytest's temporary directory."""
    import json
    from types import SimpleNamespace

    from PIL import Image

    from lab25.io_utils import write_jsonl
    from lab25.probe import run_probe

    sub = tmp_path / "submission"
    folder = sub / "images" / "probe"
    folder.mkdir(parents=True)
    golds = []
    for category in ("damage", "pod", "invoice"):
        iid = f"probe_{category}"
        Image.new("RGB", (1600, 1200)).save(folder / f"{iid}.png")
        golds.append({"image_id": iid, "split": "probe", "category": category,
                      "file": f"images/probe/{iid}.png",
                      "gold_box_norm1000": [100, 200, 400, 600]})
    write_jsonl(sub / "gold.jsonl", golds)
    calls = []

    class OfflineClient:
        model = "offline-test-only"

        def chat(self, system, user, **kwargs):
            calls.append(kwargs)
            return {"text": '{"bbox_2d": [80,80,320,240]}',
                    "processed_image_wh": [800, 400], "trace_id": kwargs["image_id"]}

    converter = SimpleNamespace(to_standard_box=lambda raw, w, h:
                                convert_with(raw, w, h, "absolute_pixels", "xyxy"))
    result = run_probe(OfflineClient(), sub, converter)
    assert (result["inferred_scale"], result["inferred_order"]) == ("absolute_pixels", "xyxy")
    assert len(calls) == 3 and all(c["stage"] == "probe" for c in calls)
    assert result["mean_iou"] == pytest.approx(1.0)
    assert len(result["hypotheses"]) == 6
    assert all(row["img_w"] == 800 and row["img_h"] == 400
               and row["iou_with_gold"] == 1.0 for row in result["images"])
    assert json.loads((sub / "convention_probe.json").read_text(encoding="utf-8")) == result
