

import difflib

import pandas as pd

from schema import MASTER_COLUMNS

FUZZY_NAME_THRESHOLD = 0.75


def _names_match(a: str, b: str) -> bool:
    if not a or not b:
        return False
    if a == b:
        return True
    return difflib.SequenceMatcher(None, a, b).ratio() >= FUZZY_NAME_THRESHOLD


def build_applicant_profiles(combined_records: pd.DataFrame) -> pd.DataFrame:
    profile_rows = []
    applicant_counter = 1

    matchable = combined_records[combined_records["date_of_birth"].notna() & (combined_records["date_of_birth"] != "")].copy()
    unmatchable = combined_records[~(combined_records["date_of_birth"].notna() & (combined_records["date_of_birth"] != ""))].copy()

    for dob, block in matchable.groupby("date_of_birth"):
        block = block.reset_index(drop=True)
        used = [False] * len(block)

        for i in range(len(block)):
            if used[i]:
                continue

            group = [i]
            used[i] = True
            base_name = block.loc[i, "name_normalized"]

            for j in range(i + 1, len(block)):
                if used[j]:
                    continue
                if _names_match(base_name, block.loc[j, "name_normalized"]):
                    group.append(j)
                    used[j] = True

            cluster = block.loc[group]
            sources = sorted(cluster["source"].unique().tolist())
            scores = cluster["score_normalized"].dropna()
            match_type = "single_source" if len(cluster) == 1 else (
                "exact" if len(set(cluster["name_normalized"])) == 1 else "fuzzy"
            )

            profile_rows.append({
                "applicant_key": f"APPL-{applicant_counter:04d}",
                "name": cluster.iloc[0]["name_raw"],
                "date_of_birth": dob,
                "blended_score": round(scores.mean(), 4) if len(scores) else None,
                "bureau_count": len(sources),
                "match_type": match_type,
            })
            applicant_counter += 1

    for _, rec in unmatchable.iterrows():
        profile_rows.append({
            "applicant_key": f"APPL-{applicant_counter:04d}",
            "name": rec["name_raw"] or "(missing name)",
            "date_of_birth": None,
            "blended_score": rec["score_normalized"],
            "bureau_count": 1,
            "match_type": "single_source",
        })
        applicant_counter += 1

    return pd.DataFrame(profile_rows, columns=MASTER_COLUMNS)
