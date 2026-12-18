"""COI Grader MVP (T-055, private, not launched).

Reads the text of a received certificate of liability insurance (ACORD 25 style,
via `pdftotext -layout`), extracts coverages, limits and expiry dates, checks
them against a requirement profile and returns an A-F grade plus fixes to ask
the vendor for. Deterministic, no network, no LLM: an LLM fallback for messy
scans is a later step.

Usage: python3 coi_grader.py cert.pdf|cert.txt requirements.json [--today YYYY-MM-DD]
"""
from __future__ import annotations
import json, re, subprocess, sys
from dataclasses import dataclass, field
from datetime import date, datetime

COVERAGES = {
    "general_liability": r"COMMERCIAL GENERAL LIABILITY|GENERAL LIABILITY",
    "auto": r"AUTOMOBILE LIABILITY|AUTO LIABILITY",
    "umbrella": r"UMBRELLA LIAB|EXCESS LIAB",
    "workers_comp": r"WORKERS COMPENSATION",
}
LIMIT_KEYS = {
    "each_occurrence": r"EACH OCCURRENCE",
    "general_aggregate": r"GEN(?:ERAL)?'?L? AGGREGATE",
    "combined_single": r"COMBINED SINGLE LIMIT",
    "el_each_accident": r"E\.?L\.? EACH ACCIDENT",
}
DATE = r"(\d{1,2}/\d{1,2}/\d{2,4})"
MONEY = r"\$\s?([\d,]{4,})"


def _d(s: str) -> date:
    fmt = "%m/%d/%Y" if len(s.split("/")[-1]) == 4 else "%m/%d/%y"
    return datetime.strptime(s, fmt).date()


@dataclass
class Coverage:
    kind: str
    policy_number: str | None = None
    effective: date | None = None
    expires: date | None = None
    additional_insured: bool = False
    waiver_of_subrogation: bool = False


@dataclass
class Cert:
    insured: str | None = None
    holder: str | None = None
    coverages: dict = field(default_factory=dict)
    limits: dict = field(default_factory=dict)


def load_text(path: str) -> str:
    if path.lower().endswith(".pdf"):
        return subprocess.run(["pdftotext", "-layout", path, "-"],
                              capture_output=True, text=True, check=True).stdout
    return open(path, encoding="utf-8").read()


def parse(text: str) -> Cert:
    cert = Cert()
    lines = text.upper().splitlines()
    for i, line in enumerate(lines):
        if cert.insured is None and re.match(r"\s*INSURED\b", line):
            nxt = next((l.strip() for l in lines[i + 1:i + 4] if l.strip()), None)
            cert.insured = nxt
        if cert.holder is None and "CERTIFICATE HOLDER" in line:
            nxt = next((l.strip() for l in lines[i + 1:i + 4] if l.strip()), None)
            cert.holder = nxt
        for kind, pat in COVERAGES.items():
            if kind not in cert.coverages and re.search(pat, line):
                # dates may sit on this line or the next two (wrapped layouts)
                window = " ".join(lines[i:i + 3])
                dates = re.findall(DATE, window)
                cov = Coverage(kind)
                if len(dates) >= 2:
                    cov.effective, cov.expires = _d(dates[0]), _d(dates[1])
                pol = re.search(r"\b([A-Z]{2,5}[- ]?\d{5,}[A-Z0-9-]*)\b", window)
                cov.policy_number = pol.group(1) if pol else None
                flags = re.findall(r"\b(Y|N)\b\s+\b(Y|N)\b", window)
                if flags:
                    cov.additional_insured = flags[0][0] == "Y"
                    cov.waiver_of_subrogation = flags[0][1] == "Y"
                cert.coverages[kind] = cov
        for key, pat in LIMIT_KEYS.items():
            m = re.search(pat + r".*?" + MONEY, line)
            if m and key not in cert.limits:
                cert.limits[key] = int(m.group(1).replace(",", ""))
    return cert


def grade(cert: Cert, req: dict, today: date) -> dict:
    issues, warnings = [], []
    for kind in req.get("required_coverages", []):
        cov = cert.coverages.get(kind)
        if cov is None:
            issues.append(f"Missing {kind.replace('_', ' ')} coverage")
            continue
        if cov.expires is None:
            issues.append(f"{kind}: no policy dates found")
        elif cov.expires < today:
            issues.append(f"{kind}: expired {cov.expires.isoformat()}")
        elif (cov.expires - today).days <= req.get("expiry_warning_days", 30):
            warnings.append(f"{kind}: expires in {(cov.expires - today).days} days")
        if kind in req.get("additional_insured_on", []) and not cov.additional_insured:
            issues.append(f"{kind}: additional insured not marked")
        if kind in req.get("waiver_on", []) and not cov.waiver_of_subrogation:
            warnings.append(f"{kind}: waiver of subrogation not marked")
    for key, minimum in req.get("min_limits", {}).items():
        got = cert.limits.get(key)
        if got is None:
            issues.append(f"Limit not found: {key}")
        elif got < minimum:
            issues.append(f"{key} ${got:,} below required ${minimum:,}")
    want_holder = req.get("certificate_holder")
    if want_holder and (not cert.holder or want_holder.upper() not in cert.holder):
        warnings.append(f"Certificate holder is not '{want_holder}'")
    score = max(0, 100 - 25 * len(issues) - 5 * len(warnings))
    letter = "A" if score >= 90 else "B" if score >= 80 else "C" if score >= 70 else "D" if score >= 50 else "F"
    if any("expired" in i or i.startswith("Missing") for i in issues):
        letter = "F"
    return {"grade": letter, "score": score, "compliant": not issues,
            "issues": issues, "warnings": warnings,
            "insured": cert.insured,
            "next_expiry": min((c.expires for c in cert.coverages.values() if c.expires), default=None)}


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 2
    today = date.fromisoformat(argv[argv.index("--today") + 1]) if "--today" in argv else date.today()
    result = grade(parse(load_text(argv[1])), json.load(open(argv[2])), today)
    print(json.dumps(result, default=str, indent=2))
    return 0 if result["compliant"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
