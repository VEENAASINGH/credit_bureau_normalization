# Credit bureau matching project

This project reads three bureau files, standardizes them, combines them, and creates one cleaned output for each person.

## Setup

Use Python 3.10.

```bash
py -3.10 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run

```bash
python src/pipeline.py
```

## Output files

- `staging/combined_records.csv`
- `final_output/applicant_profiles.csv`
- `final_output/summary.txt`

## Schema decision

- `applicant_key`: unique ID for each matched person
- `name`: final name used in the record
- `date_of_birth`: main field used to match sources
- `blended_score`: average score across the matched bureau records
- `bureau_count`: how many bureau records were linked to the same person
- `match_type`: how the link was made (`exact`, `fuzzy`, or `single_source`)

## Adding another bureau

1. Put the new raw file in `data/`.
2. Add a parser in `src/parsers/`.
3. Import it in `src/pipeline.py`.
4. Include it in the same combined data step.

The idea stays the same: standardize the file first, then combine the records and match on the same fields.

## What I am not fully happy with

This is a simple rule-based solution, not a full identity matching system. It works well when the date of birth is clear and the name is similar, but it can still be weak in edge cases where two different people share the same DOB or very similar names. 


