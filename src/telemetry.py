import json
from pathlib import Path
import numpy as np


def is_valid_strokes(strokes: object) -> bool:
    if not isinstance(strokes, list) or not strokes:
        return False

    for stroke in strokes:
        if not isinstance(stroke, (list, tuple)) or len(stroke) < 2:
            return False
        xs, ys = stroke[0], stroke[1]
        if (
            not isinstance(xs, (list, tuple))
            or not isinstance(ys, (list, tuple))
            or not xs
            or not ys
            or len(xs) != len(ys)
        ):
            return False

    return True


def _bbox(strokes: list) -> tuple[float, float, float, float]:
    # Callers must validate strokes via is_valid_strokes so min/max never hit
    # empty coordinate sequences or mismatched lengths.
    x_min = y_min = float("inf")
    x_max = y_max = float("-inf")

    for stroke in strokes:
        xs, ys = stroke[0], stroke[1]
        x_min = min(x_min, min(xs))
        y_min = min(y_min, min(ys))
        x_max = max(x_max, max(xs))
        y_max = max(y_max, max(ys))

    return x_min, y_min, x_max, y_max


def first_stroke_ratio(strokes: list) -> float | None:
    if not is_valid_strokes(strokes):
        return None

    xa_min, ya_min, xa_max, ya_max = _bbox(strokes)
    x0_min, y0_min, x0_max, y0_max = _bbox([strokes[0]])

    total_area = max(0.0, xa_max - xa_min) * max(0.0, ya_max - ya_min)
    if total_area == 0.0:
        return None

    first_stroke_area = max(0.0, x0_max - x0_min) * max(0.0, y0_max - y0_min)
    return first_stroke_area / total_area


def compute_category_baseline(path: str | Path, limit: int = 500) -> dict:
    valid_count = 0
    single_count = 0
    multi_ratios: list[float] = []

    with open(path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            if i >= limit:
                break

            record = json.loads(line)
            if not isinstance(record, dict):
                continue

            strokes = record.get("drawing")
            ratio = first_stroke_ratio(strokes)
            if ratio is None:
                continue

            valid_count += 1
            if len(strokes) == 1:
                single_count += 1
            else:
                multi_ratios.append(ratio)

    baseline: dict[str, int | float | None] = {
        "n": valid_count,
        "count_strokes_gt_1": len(multi_ratios),
        "one_stroke_rate": (single_count / valid_count) if valid_count else None,
        "q25": None,
        "q50": None,
        "q75": None,
        "iqr": None,
    }

    if not multi_ratios:
        return baseline

    # Exclude s == 1 drawings because their first-stroke ratio is always 1.0,
    # which would skew framing quartiles and collapse IQR.
    q25, q50, q75 = (float(v) for v in np.quantile(multi_ratios, [0.25, 0.50, 0.75]))
    baseline["q25"] = q25
    baseline["q50"] = q50
    baseline["q75"] = q75
    baseline["iqr"] = q75 - q25
    return baseline


def export_baselines(
    paths: dict[str, str | Path],
    out_path: str | Path = "models/stroke_baselines.json",
    limit: int = 500,
) -> None:
    baselines = {
        cat: compute_category_baseline(cat_path, limit=limit)
        for cat, cat_path in paths.items()
    }

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(baselines, f, indent=2)
