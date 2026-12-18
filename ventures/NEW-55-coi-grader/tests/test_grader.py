import json, sys, pathlib
from datetime import date
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from coi_grader import parse, grade

cert = parse((HERE / "sample_cert.txt").read_text())
req = json.loads((HERE / "requirements.json").read_text())

def test_parse():
    assert cert.insured.startswith("ACME PLUMBING")
    assert cert.coverages["general_liability"].expires == date(2027, 3, 1)
    assert cert.coverages["general_liability"].additional_insured
    assert cert.limits == {"each_occurrence": 1_000_000, "general_aggregate": 2_000_000,
                           "combined_single": 1_000_000, "el_each_accident": 500_000}

def test_grade_flags_low_el_and_expiry_soon():
    r = grade(cert, req, date(2026, 12, 18))
    assert not r["compliant"]
    assert any("el_each_accident" in i for i in r["issues"])
    assert any("workers_comp: expires in 13 days" == w for w in r["warnings"])
    assert r["grade"] == "D"

def test_expired_is_F():
    r = grade(cert, req, date(2027, 1, 5))
    assert r["grade"] == "F"
