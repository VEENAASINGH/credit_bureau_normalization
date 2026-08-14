import os
import sys
import shutil
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))

from parsers import parse_alpha, parse_beta, parse_gamma
from match import build_applicant_profiles

ROOT_DIR = os.path.join(os.path.dirname(__file__), "..")
DATA_DIR = os.path.join(ROOT_DIR, "data")
STAGING_DIR = os.path.join(ROOT_DIR, "staging")
FINAL_OUTPUT_DIR = os.path.join(ROOT_DIR, "final_output")


def run():
    os.makedirs(STAGING_DIR, exist_ok=True)
    os.makedirs(FINAL_OUTPUT_DIR, exist_ok=True)

    df_alpha = parse_alpha.parse(os.path.join(DATA_DIR, "bureau_alpha.csv"))
    df_beta = parse_beta.parse(os.path.join(DATA_DIR, "bureau_beta.json"))
    df_gamma = parse_gamma.parse(os.path.join(DATA_DIR, "bureau_gamma.xlsx"))

    combined_records = pd.concat([df_alpha, df_beta, df_gamma], ignore_index=True)
    combined_records.to_csv(os.path.join(STAGING_DIR, "combined_records.csv"), index=False)

    final_profiles = build_applicant_profiles(combined_records)
    final_profiles.to_csv(os.path.join(FINAL_OUTPUT_DIR, "applicant_profiles.csv"), index=False)

    per_source_in = combined_records.groupby("source").size()
    bureau_count_summary = final_profiles["bureau_count"].value_counts().sort_index()
    incomplete_count = int(final_profiles["date_of_birth"].isna().sum())

    lines = []
    lines.append("RECONCILIATION SUMMARY")
    lines.append("")
    lines.append("1) WHAT CAME IN")
    for source, count in per_source_in.items():
        lines.append(f"   - {source}: {count} records")
    lines.append(f"   - TOTAL: {len(combined_records)} records")
    lines.append("")
    lines.append("2) WHAT MATCHED")
    lines.append(f"   - 3 bureaus: {bureau_count_summary.get(3, 0)}")
    lines.append(f"   - 2 bureaus: {bureau_count_summary.get(2, 0)}")
    lines.append(f"   - 1 bureau: {bureau_count_summary.get(1, 0)}")
    lines.append("")
    lines.append("3) WHAT WAS INCOMPLETE")
    lines.append(f"   - missing_date_of_birth: {incomplete_count}")
    lines.append("")
    

    with open(os.path.join(FINAL_OUTPUT_DIR, "summary.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")

    


if __name__ == "__main__":
    run()
