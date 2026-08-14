import json
import pandas as pd
from schema import NORMALIZED_COLUMNS, normalize_name, scale_to_unit

SOURCE_NAME = "bureau_beta"


def parse(path: str) -> pd.DataFrame:
    with open(path, "r") as f:
        records = json.load(f)

  

    scores = pd.to_numeric(pd.Series([r.get("credit_points") for r in records]), errors="coerce").dropna()
    if not scores.empty:
        low, high = float(scores.min()), float(scores.max())
    else:
        low, high = None, None

    rows = []
    for r in records:
        name_raw = (r.get("customer") or "").strip()
        score_raw = r.get("credit_points")
        if score_raw is not None and low is not None:
            try:
                score_norm = scale_to_unit(float(score_raw), low, high)
            except Exception:
                score_norm = None
            score_scale = f"{low}-{high}"
        else:
            score_norm = None
            score_scale = None

        dob = (r.get("dob") or "").strip() or None
        address = (r.get("home_address") or "").strip() or None

        rows.append({
            "source": SOURCE_NAME,
            "source_record_id": r.get("case_id"),
            "name_raw": name_raw,
            "name_normalized": normalize_name(name_raw),
            "score_raw": score_raw,
            "score_scale": score_scale,
            "score_normalized": score_norm,
            "report_date": r.get("statement_date"),
            "date_of_birth": dob,
            "address": address,
        })

    return pd.DataFrame(rows, columns=NORMALIZED_COLUMNS)
