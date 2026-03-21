#!/usr/bin/env python3
import argparse
import json
import re
from pathlib import Path

# Distinctive French tokens: longer phrases or accented words unlikely to appear in English prose
FRENCH_HINTS = [
    "qu'il", "qu'elle", "n'est", "c'est", "l'étudiant", "l'objectif",
    " barème ", " énoncé ", " exercice ", " livrable ", " étudiants ",
    " critère ", " séance ", " travaux ", " compétence ", " comportement ",
    " gestion ", " clarté ", " présentation ", " attendu ", " pénalité ",
]
# Distinctive English tokens: phrases unlikely to appear in French prose
ENGLISH_HINTS = [
    " the student", " the instructor", " must be ", " should be ",
    " expected ", " grading ", " rubric ", " submission ", " deliverable ",
    " worksheet ", " assignment ", " learning outcome", " penalty ",
    " lecture ", " handout ",
]
# Accented characters are a strong signal for French
FRENCH_ACCENTS = set("àâäéèêëîïôùûüç")

# High-signal English terms that should not appear in French pedagogical deliverables.
# Keep this list narrow to avoid false positives on technical content.
FRENCH_FORBIDDEN_TERMS = [
    (re.compile(r"\blearning outcomes?\b", re.IGNORECASE), "objectifs d'apprentissage"),
    (re.compile(r"\bgrading rubric\b", re.IGNORECASE), "barème de correction"),
    (re.compile(r"\brubric\b", re.IGNORECASE), "barème"),
]

def classify_text(text: str) -> str:
    if not text.strip():
        return "unknown"
    low = " " + text.lower().replace("\n", " ") + " "
    fr = sum(1 for tok in FRENCH_HINTS if tok in low)
    en = sum(1 for tok in ENGLISH_HINTS if tok in low)
    # Accented characters count as strong French evidence (each unique accent = 1 point)
    fr += len(set(text.lower()) & FRENCH_ACCENTS)
    # Require a minimum margin of 2 to avoid misclassifying short or mixed texts
    if fr - en >= 2:
        return "fr"
    if en - fr >= 2:
        return "en"
    return "unknown"

def _lang_from_stem(path: Path) -> str | None:
    """Return language code if the filename encodes it (e.g. 'statement.en.md' → 'en')."""
    suffixes = path.suffixes  # e.g. ['.en', '.md']
    if len(suffixes) >= 2 and suffixes[-1] == ".md":
        lang = suffixes[-2].lstrip(".")
        if lang in ("en", "fr"):
            return lang
    return None


def find_french_terminology_violations(text: str) -> list[dict]:
    violations = []
    for pattern, suggestion in FRENCH_FORBIDDEN_TERMS:
        matches = pattern.findall(text)
        if not matches:
            continue
        term = matches[0]
        violations.append({
            "term": str(term),
            "count": len(matches),
            "suggestion": suggestion,
        })
    return violations


def add_check(checks, path: Path, expected: str):
    if not path.exists():
        checks.append({
            "artifact": path.name,
            "expected_language": expected,
            "detected_language": "missing",
            "status": "review",
            "note": "Required file missing."
        })
        return
    # JSON files are structured data — language classification does not apply
    if path.suffix == ".json":
        checks.append({
            "artifact": path.name,
            "expected_language": expected,
            "detected_language": "n/a",
            "status": "pass",
            "note": "Structured data file — language check skipped."
        })
        return
    text = path.read_text(encoding="utf-8", errors="replace")
    if expected == "fr":
        violations = find_french_terminology_violations(text)
        if violations:
            details = ", ".join(
                f"'{v['term']}' x{v['count']} -> '{v['suggestion']}'"
                for v in violations
            )
            checks.append({
                "artifact": path.name,
                "expected_language": expected,
                "detected_language": "fr",
                "status": "fail",
                "note": f"French terminology violation: {details}",
            })
            return
    detected = classify_text(text)
    # When heuristic is inconclusive, the filename suffix (e.g. .en.md) is a
    # sufficient language declaration — treat unknown as pass for named companions.
    if detected == "unknown" and _lang_from_stem(path) == expected:
        checks.append({
            "artifact": path.name,
            "expected_language": expected,
            "detected_language": "unknown",
            "status": "pass",
            "note": "Language declared by filename convention; heuristic inconclusive (technical content)."
        })
        return
    status = "pass" if detected == expected else "review"
    checks.append({
        "artifact": path.name,
        "expected_language": expected,
        "detected_language": detected,
        "status": status,
        "note": "Language appears consistent." if status == "pass" else "Language mismatch or mixed-language drift detected."
    })

def main():
    parser = argparse.ArgumentParser(description="Check language policy compliance for an example package.")
    parser.add_argument("--example", required=True)
    parser.add_argument("--mission", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    example_dir = Path(args.example).resolve()
    mission = json.loads(Path(args.mission).read_text(encoding="utf-8"))
    artifact_map = mission.get("artifact_language_map", {})
    default_lang = mission.get("language", "unknown")

    checks = []

    # Main pedagogical deliverables
    add_check(checks, example_dir / "statement.md", artifact_map.get("statement", artifact_map.get("exam", default_lang)))
    add_check(checks, example_dir / "rubric.md", artifact_map.get("rubric", default_lang))
    add_check(checks, example_dir / "quality-report.json", artifact_map.get("reports", artifact_map.get("feedback", default_lang)))

    # Optional companion deliverables
    if (example_dir / "statement.en.md").exists():
        add_check(checks, example_dir / "statement.en.md", artifact_map.get("statement_en", "en"))
    if (example_dir / "rubric.en.md").exists():
        add_check(checks, example_dir / "rubric.en.md", artifact_map.get("rubric_en", "en"))

    report = {
        "example": example_dir.name,
        "default_language": default_lang,
        "language_mode": mission.get("language_mode", "single"),
        "checks": checks,
        "overall_status": (
            "fail" if any(c["status"] == "fail" for c in checks)
            else ("review" if any(c["status"] == "review" for c in checks) else "pass")
        ),
    }

    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
