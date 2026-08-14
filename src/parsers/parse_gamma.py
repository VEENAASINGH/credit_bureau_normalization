import pandas as pd
from schema import NORMALIZED_COLUMNS, normalize_name, scale_to_unit

SOURCE_NAME = "bureau_gamma"


def parse(path: str) -> pd.DataFrame:
    df = pd.read_excel(path)


    scores = pd.to_numeric(df["rating"], errors="coerce").dropna()
    if not scores.empty:
        low, high = float(scores.min()), float(scores.max())
    else:
        low, high = None, None

    rows = []
    for _, r in df.iterrows():
        name_raw = (r.get("applicant") or "").strip()
        score_raw = r.get("rating")
        if score_raw not in (None, "", "nan") and low is not None:
            try:
                score_norm = scale_to_unit(float(score_raw), low, high)
            except Exception:
                score_norm = None
            score_scale = f"{low}-{high}"
        else:
            score_norm = None
            score_scale = None

        rows.append({
            "source": SOURCE_NAME,
            "source_record_id": r.get("reference"),
            "name_raw": name_raw,
            "name_normalized": normalize_name(name_raw),
            "score_raw": score_raw,
            "score_scale": score_scale,
            "score_normalized": score_norm,
            "report_date": r.get("reported"),
            "date_of_birth": r.get("birth") or None,
            "address": (r.get("location") or "").strip() or None,
        })

    return pd.DataFrame(rows, columns=NORMALIZED_COLUMNS)
