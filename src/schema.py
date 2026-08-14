import re

NORMALIZED_COLUMNS = [
    "source",
    "source_record_id",
    "name_raw",
    "name_normalized",
    "score_raw",
    "score_scale",
    "score_normalized",
    "report_date",
    "date_of_birth",
    "address",
]

MASTER_COLUMNS = [
    "applicant_key",
    "name",
    "date_of_birth",
    "blended_score",
    "bureau_count",
    "match_type",
]


def normalize_name(name: str) -> str:
    if not name:
        return ""
    cleaned = re.sub(r"[^\w\s]", "", name).upper()
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def scale_to_unit(value: float, low: float, high: float) -> float:
    if value is None:
        return None
    return round((float(value) - low) / (high - low), 4)
