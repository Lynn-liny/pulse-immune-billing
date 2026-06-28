import argparse
import csv
import json
from dataclasses import asdict

from api.client import PulseApiClient
from config import DASHBOARD_DIR, DATA_DIR, FACILITY_IDS, OUTPUT_DIR
from decision.engine import build_patient_result


def load_sample() -> list[dict]:
    return json.loads((DATA_DIR / "sample_patients.json").read_text())


def load_api(facility_ids: tuple[int, ...], limit: int | None = None) -> list[dict]:
    client = PulseApiClient()
    bundles = []
    for facility_id in facility_ids:
        remaining = None if limit is None else max(limit - len(bundles), 0)
        if remaining == 0:
            break
        bundles.extend(client.fetch_facility_bundle(facility_id, remaining))
        if limit is not None and len(bundles) >= limit:
            return bundles[:limit]
    return bundles


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Pulse wound billing pipeline.")
    parser.add_argument("--sample", action="store_true", help="Run on included synthetic sample data.")
    parser.add_argument("--api", action="store_true", help="Run against the official hackathon API.")
    parser.add_argument("--facility", type=int, choices=FACILITY_IDS, help="Only fetch one facility.")
    parser.add_argument("--limit", type=int, help="Stop after this many patients for a quick smoke test.")
    args = parser.parse_args()

    facility_ids = (args.facility,) if args.facility else FACILITY_IDS
    bundles = load_api(facility_ids, args.limit) if args.api else load_sample()
    results = [asdict(build_patient_result(bundle)) for bundle in bundles]

    OUTPUT_DIR.mkdir(exist_ok=True)
    DASHBOARD_DIR.mkdir(exist_ok=True)

    payload = {
        "summary": summarize(results),
        "patients": results,
    }
    (OUTPUT_DIR / "results.json").write_text(json.dumps(payload, indent=2))
    write_csv(results)

    # Static dashboard fallback reads this copy when hosted from dashboard/.
    (DASHBOARD_DIR / "output.json").write_text(json.dumps(payload, indent=2))

    print(json.dumps(payload["summary"], indent=2))


def summarize(results: list[dict]) -> dict:
    summary = {
        "Total Patients": len(results),
        "Ready to Bill": 0,
        "Need More Information": 0,
        "Needs Human Review": 0,
        "Not Eligible": 0,
        "LLM Calls Avoided": 0,
        "LLM Recommended": 0,
    }
    for result in results:
        summary[result["route"]] += 1
        if result["evidence"]["llm_recommended"]:
            summary["LLM Recommended"] += 1
        else:
            summary["LLM Calls Avoided"] += 1
    return summary


def write_csv(results: list[dict]) -> None:
    path = OUTPUT_DIR / "results.csv"
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "patient_id",
                "name",
                "facility_id",
                "route",
                "recommendation",
                "reason",
                "wound_type",
                "stage",
                "location",
                "length_cm",
                "width_cm",
                "depth_cm",
                "drainage_amount",
                "missing_fields",
                "confidence",
            ],
        )
        writer.writeheader()
        for result in results:
            evidence = result["evidence"]
            writer.writerow(
                {
                    "patient_id": result["patient_id"],
                    "name": result["name"],
                    "facility_id": result["facility_id"],
                    "route": result["route"],
                    "recommendation": result["recommendation"],
                    "reason": result["reason"],
                    "wound_type": evidence["wound_type"],
                    "stage": evidence["stage"],
                    "location": evidence["location"],
                    "length_cm": evidence["length_cm"],
                    "width_cm": evidence["width_cm"],
                    "depth_cm": evidence["depth_cm"],
                    "drainage_amount": evidence["drainage_amount"],
                    "missing_fields": ", ".join(evidence["missing_fields"]),
                    "confidence": evidence["confidence"],
                }
            )


if __name__ == "__main__":
    main()
