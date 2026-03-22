#!/usr/bin/env python3
import argparse
import csv
import hashlib
import json
import math
import re
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

ALLOWED_EXT = {".py", ".java", ".c", ".h", ".cpp", ".hpp", ".rs", ".js", ".ts", ".txt", ".md"}
CONTROL_KEYWORDS = [
    "if", "else", "for", "while", "switch", "case", "try", "except", "catch", "return", "break", "continue"
]


@dataclass
class StudentProfile:
    student_id: str
    files: list[str]
    token_set: set[str]
    ngram_set: set[str]
    keyword_vec: dict[str, int]


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def _normalize(text: str) -> str:
    text = re.sub(r"//.*?$", " ", text, flags=re.MULTILINE)
    text = re.sub(r"#.*?$", " ", text, flags=re.MULTILINE)
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.DOTALL)
    text = text.lower()
    text = re.sub(r"\b[a-z_][a-z0-9_]*\b", " id ", text)
    text = re.sub(r"\d+", " num ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9_+\-*/=<>!]+", text)


def _ngrams(tokens: list[str], n: int = 5) -> set[str]:
    if len(tokens) < n:
        return set()
    out = set()
    for i in range(len(tokens) - n + 1):
        chunk = " ".join(tokens[i:i + n])
        out.add(hashlib.sha1(chunk.encode("utf-8")).hexdigest()[:16])
    return out


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 0.0
    return len(a & b) / len(a | b)


def _cosine(a: dict[str, int], b: dict[str, int]) -> float:
    keys = set(a) | set(b)
    if not keys:
        return 0.0
    dot = sum(a.get(k, 0) * b.get(k, 0) for k in keys)
    na = math.sqrt(sum(a.get(k, 0) ** 2 for k in keys))
    nb = math.sqrt(sum(b.get(k, 0) ** 2 for k in keys))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def _collect_profiles(root: Path) -> list[StudentProfile]:
    if not root.exists() or not root.is_dir():
        return []

    profiles = []
    for student_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        texts = []
        files = []
        for f in sorted(student_dir.rglob("*")):
            if not f.is_file():
                continue
            if f.suffix.lower() and f.suffix.lower() not in ALLOWED_EXT:
                continue
            content = _read_text(f)
            if not content.strip():
                continue
            texts.append(content)
            files.append(str(f.relative_to(root)))

        joined = "\n".join(texts)
        norm = _normalize(joined)
        toks = _tokens(norm)
        kw = {k: toks.count(k) for k in CONTROL_KEYWORDS}

        profiles.append(StudentProfile(
            student_id=student_dir.name,
            files=files,
            token_set=set(toks),
            ngram_set=_ngrams(toks),
            keyword_vec=kw,
        ))

    return profiles


def _cluster_edges(edges: list[tuple[str, str]], nodes: set[str]) -> list[list[str]]:
    parent = {n: n for n in nodes}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        pa, pb = find(a), find(b)
        if pa != pb:
            parent[pb] = pa

    for a, b in edges:
        union(a, b)

    clusters = {}
    for n in nodes:
        clusters.setdefault(find(n), []).append(n)

    return sorted([sorted(v) for v in clusters.values() if len(v) > 1], key=lambda c: (-len(c), c))


def main():
    parser = argparse.ArgumentParser(description="Check academic integrity risks across a batch of submissions.")
    parser.add_argument("--submissions-dir", help="Directory containing one subdirectory per student submission")
    parser.add_argument("--evidence-dir", help="Fallback directory containing one subdirectory per student evidence")
    parser.add_argument("--output", required=True, help="Path to integrity-report.json")
    parser.add_argument("--summary-csv", help="Path to integrity-summary.csv (default: next to output)")
    parser.add_argument("--cases-dir", help="Directory for case markdown files (default: next to output)")
    parser.add_argument("--review-threshold", type=float, default=0.72)
    parser.add_argument("--fail-threshold", type=float, default=0.90)
    args = parser.parse_args()

    if not args.submissions_dir and not args.evidence_dir:
        raise SystemExit("Provide at least one of --submissions-dir or --evidence-dir")

    source = Path(args.submissions_dir).resolve() if args.submissions_dir else Path(args.evidence_dir).resolve()
    if not source.exists() or not source.is_dir():
        raise SystemExit(f"Source directory not found: {source}")

    profiles = _collect_profiles(source)
    if len(profiles) < 2:
        report = {
            "overall_status": "review",
            "policy_note": "Insufficient submissions for pairwise integrity analysis.",
            "method": {
                "review_threshold": args.review_threshold,
                "fail_threshold": args.fail_threshold,
                "formula": "0.45*token_jaccard + 0.40*ngram_jaccard + 0.15*keyword_cosine"
            },
            "students_analyzed": len(profiles),
            "pair_findings": [],
            "clusters": [],
            "alternative_explanations": [
                "Starter template may dominate available content.",
                "Submission set too small for reliable clustering."
            ]
        }
        out = Path(args.output)
        out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {out}")
        return

    pair_findings = []
    risky_edges = []
    risk_by_student = {p.student_id: 0.0 for p in profiles}
    profile_by_id = {p.student_id: p for p in profiles}

    for a, b in combinations(profiles, 2):
        token_sim = _jaccard(a.token_set, b.token_set)
        ngram_sim = _jaccard(a.ngram_set, b.ngram_set)
        kw_sim = _cosine(a.keyword_vec, b.keyword_vec)
        combined = 0.45 * token_sim + 0.40 * ngram_sim + 0.15 * kw_sim

        if combined < args.review_threshold:
            continue

        signals = []
        if token_sim >= 0.75:
            signals.append("high-token-overlap")
        if ngram_sim >= 0.70:
            signals.append("high-fingerprint-overlap")
        if kw_sim >= 0.90:
            signals.append("near-identical-control-flow-profile")

        finding = {
            "pair": [a.student_id, b.student_id],
            "scores": {
                "token_jaccard": round(token_sim, 4),
                "ngram_jaccard": round(ngram_sim, 4),
                "keyword_cosine": round(kw_sim, 4),
                "combined": round(combined, 4),
            },
            "severity": "fail" if combined >= args.fail_threshold else "review",
            "signals": signals or ["composite-similarity-threshold"],
            "evidence_excerpt": "Similarity is based on normalized structural/token fingerprints. Manual review required.",
            "alternative_explanations": [
                "Shared starter template or constrained assignment scaffold.",
                "Common canonical solution for low-variance exercise.",
                "Group discussion without direct code copying."
            ]
        }
        pair_findings.append(finding)
        risky_edges.append((a.student_id, b.student_id))
        risk_by_student[a.student_id] = max(risk_by_student[a.student_id], combined)
        risk_by_student[b.student_id] = max(risk_by_student[b.student_id], combined)

    nodes = set(risk_by_student)
    clusters = _cluster_edges(risky_edges, nodes)

    severe_pairs = [f for f in pair_findings if f["severity"] == "fail"]
    affected_students = {s for f in pair_findings for s in f["pair"]}
    affected_ratio = len(affected_students) / len(profiles) if profiles else 0.0

    overall_status = "pass"
    if pair_findings:
        overall_status = "review"
    if severe_pairs and len(affected_students) >= 3 and affected_ratio >= 0.50:
        overall_status = "fail"

    report = {
        "overall_status": overall_status,
        "policy_note": "No automatic grade penalty must be applied. Findings are evidence for human attestation only.",
        "method": {
            "source_directory": str(source),
            "review_threshold": args.review_threshold,
            "fail_threshold": args.fail_threshold,
            "formula": "0.45*token_jaccard + 0.40*ngram_jaccard + 0.15*keyword_cosine"
        },
        "students_analyzed": len(profiles),
        "pair_findings": pair_findings,
        "clusters": [
            {
                "cluster_id": f"CASE-{idx:03d}",
                "members": members,
                "max_member_risk": round(max(risk_by_student[m] for m in members), 4),
            }
            for idx, members in enumerate(clusters, start=1)
        ],
        "alternative_explanations": [
            "Template-heavy assignments can inflate similarity scores.",
            "Short submissions are statistically noisier.",
            "Parallel work sessions may produce convergent code shape."
        ]
    }

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    summary_csv = Path(args.summary_csv) if args.summary_csv else output.with_name("integrity-summary.csv")
    summary_csv.parent.mkdir(parents=True, exist_ok=True)
    with summary_csv.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["student_id", "risk_score", "flagged"])
        for sid in sorted(profile_by_id):
            score = round(risk_by_student.get(sid, 0.0), 4)
            writer.writerow([sid, score, "yes" if score >= args.review_threshold else "no"])

    cases_dir = Path(args.cases_dir) if args.cases_dir else output.with_name("integrity-cases")
    cases_dir.mkdir(parents=True, exist_ok=True)
    for cluster in report["clusters"]:
        case_file = cases_dir / f"{cluster['cluster_id'].lower()}.md"
        members = set(cluster["members"])
        related_pairs = [f for f in pair_findings if set(f["pair"]).issubset(members)]
        lines = [
            f"# Integrity Case {cluster['cluster_id']}",
            "",
            "## Members",
        ]
        lines += [f"- {m}" for m in cluster["members"]]
        lines += [
            "",
            "## Pair Findings",
        ]
        for finding in related_pairs:
            p = " vs ".join(finding["pair"])
            score = finding["scores"]["combined"]
            sig = ", ".join(finding["signals"])
            lines.append(f"- {p}: combined={score} ({finding['severity']}) [{sig}]")
        lines += [
            "",
            "## Decision Policy",
            "- This case requires human attestation.",
            "- No automatic grade change is allowed based on this file.",
        ]
        case_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Wrote {output}")
    print(f"Wrote {summary_csv}")
    print(f"Wrote {cases_dir}")


if __name__ == "__main__":
    main()
