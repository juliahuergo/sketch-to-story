def is_valid_strokes(strokes: list) -> bool:
    if not strokes:
        return False

    for stroke in strokes:
        if len(stroke) < 2:
            return False
        xs, ys = stroke[:2]
        if not xs or not ys or len(xs) != len(ys):
            return False

    return True


def bbox(strokes: list) -> tuple:
    if not is_valid_strokes(strokes):
        raise ValueError("Strokes is not a valid list")
    
    x_min = y_min = float("inf")
    x_max = y_max = float("-inf")

    for stroke in strokes:
        xs, ys = stroke[:2]
        x_min = min(x_min, min(xs))
        y_min = min(y_min, min(ys))
        x_max = max(x_max, max(xs))
        y_max = max(y_max, max(ys))

    return x_min, y_min, x_max, y_max


def first_stroke_ratio(strokes: list) -> float | None:
    if not is_valid_strokes(strokes):
        raise ValueError("Strokes is not a valid list")
    
    xa_min, ya_min, xa_max, ya_max = bbox(strokes)
    x0_min, y0_min, x0_max, y0_max = bbox([strokes[0]])

    total_area = max(0, xa_max-xa_min) * max(0, ya_max-ya_min)
    if total_area == 0:
        return None
    first_stroke_area = max(0, x0_max-x0_min) * max(0, y0_max-y0_min)

    return first_stroke_area / total_area

