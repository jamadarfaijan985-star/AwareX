from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    BASE_DIR
    / "data"
    / "raw"
    / "schemes"
    / "scheme_matching_synthetic.csv"
)


def get_scheme_matches(data: dict):

    df = pd.read_csv(DATA_PATH)

    sector = data.get("sector", "")
    enterprise_size = data.get("enterprise_size", "")
    enterprise_stage = data.get("enterprise_stage", "")
    target_group = data.get("target_group", "")

    matches = []

    for _, row in df.iterrows():

        score = 0
        reasons = []

        # ----------------------------------------------
        # Source verification
        # ----------------------------------------------

        if str(row["source_status"]).upper() == "OFFICIAL":
            score += 30
            reasons.append("Official source")

        # ----------------------------------------------
        # Sector
        # ----------------------------------------------

        row_sector = str(row["sector"]).strip().lower()

        if not sector or row_sector == "all":
            score += 15
        elif row_sector == str(sector).strip().lower():
            score += 25
            reasons.append("Sector matches")

        # ----------------------------------------------
        # Enterprise size
        # ----------------------------------------------

        row_size = str(
            row["target_enterprise_size"]
        ).strip().lower()

        if not enterprise_size or row_size == "all":
            score += 10
        elif row_size == str(
            enterprise_size
        ).strip().lower():
            score += 20
            reasons.append("Enterprise size matches")

        # ----------------------------------------------
        # Enterprise stage
        # ----------------------------------------------

        row_stage = str(
            row["enterprise_stage"]
        ).strip().lower()

        if not enterprise_stage or row_stage == "all":
            score += 10
        elif row_stage == str(
            enterprise_stage
        ).strip().lower():
            score += 15
            reasons.append("Enterprise stage matches")

        # ----------------------------------------------
        # Target group
        # ----------------------------------------------

        row_group = str(
            row["target_group"]
        ).strip().lower()

        if not target_group or row_group == "all":
            score += 5
        elif row_group == str(
            target_group
        ).strip().lower():
            score += 15
            reasons.append("Target group matches")

        # ----------------------------------------------
        # Match category
        # ----------------------------------------------

        if score >= 75:
            match_level = "STRONG_MATCH"
        elif score >= 50:
            match_level = "POTENTIAL_MATCH"
        else:
            match_level = "LOW_MATCH"

        matches.append({
            "scheme_name": row["scheme_name"],
            "match_score": min(score, 100),
            "match_level": match_level,
            "support_purpose": row["support_purpose"],
            "indicative_support_pct": row[
                "indicative_support_pct"
            ],
            "documentation_complexity": row[
                "documentation_complexity"
            ],
            "source_status": row["source_status"],
            "reasons": reasons,
            "note": row["note"],
        })

    # Highest score first
    matches.sort(
        key=lambda x: x["match_score"],
        reverse=True
    )

    return {
        "total_schemes_checked": len(matches),
        "matches": matches[:10],
    }