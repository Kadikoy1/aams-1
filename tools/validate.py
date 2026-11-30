"""Validate AAMS-1 Mandates against the schema and the chain rules.

Every file in examples/ MUST pass. Every file in examples/invalid/ MUST fail.
Nested Mandates are additionally checked for the section 7 rules that a
schema cannot express: same attributee as the parent, no widening, and
attribution of the `nest` class in the parent.

Usage: python3 tools/validate.py <repo-root>
"""
import json
import sys
from decimal import Decimal
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

root = Path(sys.argv[1])
schema = json.loads((root / "schemas" / "aams-1-mandate.schema.json").read_text())
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema, format_checker=FormatChecker())


def schema_errors(m):
    return [f"{'/'.join(map(str, e.path)) or '<root>'}: {e.message}" for e in validator.iter_errors(m)]


def chain_errors(child, parent):
    errs = []
    if child["attributeeRef"] != parent["attributeeRef"]:
        errs.append("nested Mandate names a different attributee from its parent")
    nest = [e for e in parent["scope"]["entries"] if e["actionClass"] == "nest" and e["effect"] == "attribute"]
    if child["issuerRef"] != parent["attributeeRef"] and not nest:
        errs.append("parent does not attribute the nest class, so the agent's issue of this Mandate is not attributed")
    if parent.get("maxNestDepth", 0) < 1:
        errs.append("parent maxNestDepth does not permit a further level")
    if child.get("maxNestDepth", 0) > parent.get("maxNestDepth", 0) - 1:
        errs.append("nested maxNestDepth exceeds the parent's remaining depth")
    if not set(child["purposes"]) <= set(parent["purposes"]):
        errs.append("nested purposes are wider than the parent's")
    if child["validFrom"] < parent["validFrom"] or child["notAfter"] > parent["notAfter"]:
        errs.append("nested validity window falls outside the parent's")
    if child["tier"] > parent["tier"]:
        errs.append("nested tier exceeds the parent's")
    parent_classes = {e["actionClass"] for e in parent["scope"]["entries"] if e["effect"] == "attribute"}
    for e in child["scope"]["entries"]:
        if e["effect"] == "attribute" and e["actionClass"] not in parent_classes:
            errs.append(f"nested Mandate attributes class '{e['actionClass']}' that the parent does not")
    plimits = [c.get("limit", {}) for c in parent["controls"]]
    for c in child["controls"]:
        lim = c.get("limit")
        if not lim:
            continue
        for key in ("perAct", "aggregate"):
            if key in lim:
                caps = [Decimal(p[key]) for p in plimits if key in p and p.get("currency") == lim.get("currency")]
                if caps and Decimal(lim[key]) > min(caps):
                    errs.append(f"nested {key} exceeds the parent's")
    return errs


def load_dir(d):
    return {p.name: json.loads(p.read_text()) for p in sorted(d.glob("*.json"))}


attr_schema = json.loads((root / "schemas" / "aams-1-attribution.schema.json").read_text())
Draft202012Validator.check_schema(attr_schema)
attr_validator = Draft202012Validator(attr_schema, format_checker=FormatChecker())

valid = load_dir(root / "examples")
invalid = load_dir(root / "examples" / "invalid")
by_id = {m["mandateId"]: m for m in valid.values()}
failures = 0

for name, m in valid.items():
    errs = schema_errors(m)
    if "parentMandateRef" not in m and m["issuerRef"] != m["attributeeRef"]:
        errs.append("root Mandate must be issued by its attributee")
    if not m["signature"]["keyRef"].startswith(m["issuerRef"] + "#"):
        errs.append("signature key is not a verification method of the issuer")
    if "parentMandateRef" in m:
        parent = by_id.get(m["parentMandateRef"])
        errs += chain_errors(m, parent) if parent else ["parent Mandate not found"]
    print(("PASS " if not errs else "FAIL ") + name)
    for e in errs:
        print("     " + e)
    failures += bool(errs)

for name, m in invalid.items():
    errs = schema_errors(m)
    print(("REJECTED " if errs else "WRONGLY ACCEPTED ") + "invalid/" + name)
    failures += not errs

avalid = load_dir(root / "examples" / "attribution")
ainvalid = load_dir(root / "examples" / "invalid" / "attribution")
for name, o in avalid.items():
    errs = [e.message for e in attr_validator.iter_errors(o)]
    if o["mandateId"] not in by_id:
        errs.append("Mandate not found")
    else:
        m = by_id[o["mandateId"]]
        if o["attributeeRef"] != m["attributeeRef"] or o["agentRef"] != m["agentRef"]:
            errs.append("attributee or agent differs from the Mandate's")
        named = {a for c in m["controls"] if c["controlId"] in o["controlRefs"] for a in c.get("adopters", [])}
        for ad in o.get("adoptions", []):
            if ad["adopterRef"] not in named:
                errs.append(f"{ad['adopterRef']} is not an adopter named in the Mandate")
        if o["basis"] == "adopted":
            quorum = max((c.get("quorum", 1) for c in m["controls"] if c["controlId"] in o["controlRefs"]), default=1)
            if len({a["adopterRef"] for a in o["adoptions"] if a["decision"] == "adopt"}) < quorum:
                errs.append("adoptions do not reach quorum")
    print(("PASS " if not errs else "FAIL ") + "attribution/" + name)
    for e in errs:
        print("     " + e)
    failures += bool(errs)
for name, o in ainvalid.items():
    errs = list(attr_validator.iter_errors(o))
    print(("REJECTED " if errs else "WRONGLY ACCEPTED ") + "invalid/attribution/" + name)
    failures += not errs

print(f"\n{len(valid)} Mandates, {len(avalid)} Attribution Records valid; {len(invalid) + len(ainvalid)} negative cases; {failures} failure(s)")
sys.exit(1 if failures else 0)
print(f"\n{len(valid)} valid, {len(invalid)} negative cases, {failures} failure(s)")
sys.exit(1 if failures else 0)
