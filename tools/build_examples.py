"""Generate the AAMS-1 v0.2 example Mandates from the specification's worked examples.

Usage: python3 tools/build_examples.py <repo-root>
"""
import copy
import json
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
spec = (root / "AAMS-1_Specification_v0_2.md").read_text()
blocks = re.findall(r"```json\n(.*?)```", spec, re.S)


def load(block):
    return json.loads(block.replace("…", ""))


ex = root / "examples"
neg = root / "examples" / "invalid"
ex.mkdir(exist_ok=True)
neg.mkdir(exist_ok=True)


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


# A. Root Mandate (Appendix A)
root_m = load(blocks[0])
dump(ex / "01-tier2-payagent-root.json", root_m)

# A2. Root Mandate version 002 attributing the nest class (parent of Appendix B)
v2 = copy.deepcopy(root_m)
v2["mandateId"] = "aams1:base:0x7a3f9c21:002"
v2["maxNestDepth"] = 1
v2["scope"]["entries"].append({"actionClass": "nest", "effect": "attribute", "controlRefs": []})
v2["prevHash"] = "sha256:4f1c0000"
v2["statusEndpoint"] = "https://aams-1.org/status/aams1:base:0x7a3f9c21:002"
dump(ex / "02-tier2-payagent-root-v2-nest.json", v2)

# B. Nested Mandate (Appendix B)
dump(ex / "03-tier2-nested-recon.json", load(blocks[1]))

# C. ACAS-1 disclosure profile — a Mandate that satisfies ACAS-1 section 9.1 by construction
disc = {
    "aams": "0.2",
    "mandateId": "aams1:base:0x51d0a7e2:001",
    "attributeeRef": "did:ais1:sponsor:counterparty-047-principal",
    "agentRef": "did:ais1:base:counterparty-agent-047",
    "issuerRef": "did:ais1:sponsor:counterparty-047-principal",
    "tier": 2,
    "purposes": ["counterparty_assessment_for_payment"],
    "scope": {
        "defaultEffect": "exclude",
        "entries": [{
            "actionClass": "disclosure",
            "effect": "attribute",
            "qualifier": {
                "stepTypes": ["identity_verification", "beneficial_ownership", "purpose_and_nature",
                              "sanctions_screening", "pep_screening", "ongoing_monitoring"],
                "audiences": ["did:ais1:base:assessing-agent-012", "class:licensed-payment-institution"]
            }
        }]
    },
    "controls": [],
    "enforcementRef": "aes1:base:enclave-counterparty-047",
    "validFrom": "2026-12-01T00:00:00Z",
    "notAfter": "2027-05-31T23:59:59Z",
    "revocationEffect": "prospective",
    "status": "active",
    "statusHistory": [{"state": "active", "at": "2026-12-01T00:00:00Z"}],
    "statusEndpoint": "https://mandates.operator.example.com/aams/status/aams1:base:0x51d0a7e2:001",
    "anchor": {"chainId": "eip155:8453", "contract": "0x51d0a7e2", "contentHash": "sha256:c3a1"},
    "signature": {"alg": "EdDSA", "hashAlg": "SHA-256", "canonicalisation": "JCS",
                  "keyRef": "did:ais1:sponsor:counterparty-047-principal#key-1", "value": "z2kFbXr7"}
}
dump(ex / "04-tier2-acas1-disclosure.json", disc)

# D. Tier III constituted Mandate
t3 = copy.deepcopy(root_m)
t3["mandateId"] = "aams1:base:0x9e44b0c1:001"
t3["tier"] = 3
t3["attributeeRef"] = t3["issuerRef"] = "did:ais1:sponsor:example-operating-co-bm"
t3["signature"]["keyRef"] = "did:ais1:sponsor:example-operating-co-bm#key-1"
t3["resolutionRef"] = "bm:roc:example-operating-co-bm:board-resolution:2026-12-01-01"
t3["agentRef"] = "did:ais1:base:operating-agent-001"
t3["controls"][0]["adopters"] = ["did:ais1:sponsor:example-parent-holdings", "did:ais1:sponsor:example-officer-01"]
t3["controls"][0]["quorum"] = 1
t3["controls"][0]["adoptionPath"]["route"] = ["did:ais1:sponsor:example-officer-01", "did:ais1:sponsor:example-parent-holdings"]
t3["statusEndpoint"] = "https://aams-1.org/status/aams1:base:0x9e44b0c1:001"
dump(ex / "05-tier3-constituted.json", t3)

# Negative cases — each MUST fail validation
def bad(name, mutate):
    m = copy.deepcopy(root_m)
    mutate(m)
    dump(neg / name, m)

bad("agent-as-attributee.json", lambda m: m.__setitem__("attributeeRef", "did:ais1:base:payagent-001"))
bad("no-expiry.json", lambda m: m.pop("notAfter"))
bad("no-purpose.json", lambda m: m.__setitem__("purposes", []))
bad("wildcard-purpose.json", lambda m: m.__setitem__("purposes", ["all"]))
bad("retroactive-revocation.json", lambda m: m.__setitem__("revocationEffect", "retroactive"))
bad("tier2-default-attribute.json", lambda m: m["scope"].__setitem__("defaultEffect", "attribute"))
bad("tier2-attributing-fallback.json", lambda m: m["controls"][0]["adoptionPath"].__setitem__("fallback", "attribute"))
bad("agent-as-adopter.json", lambda m: m["controls"][0].__setitem__("adopters", ["did:ais1:base:payagent-001"]))
bad("numeric-amount.json", lambda m: m["controls"][0]["limit"].__setitem__("perAct", 10000))
bad("wildcard-qualifier.json", lambda m: m["scope"]["entries"][0]["qualifier"].__setitem__("instrument", ["*"]))
bad("v01-grantor-field.json", lambda m: m.__setitem__("grantorRef", m["attributeeRef"]))

def no_steptypes(m):
    m["scope"]["entries"].append({"actionClass": "disclosure", "effect": "attribute",
                                  "qualifier": {"audiences": ["class:bank"]}})
bad("disclosure-without-steptypes.json", no_steptypes)

def tier3_no_recognition(m):
    m["tier"] = 3
bad("tier3-without-resolution.json", tier3_no_recognition)

# Attribution Records — Appendix A payments
att = ex / "attribution"; att.mkdir(exist_ok=True)
natt = neg / "attribution"; natt.mkdir(exist_ok=True)
sig = lambda k: {"alg": "EdDSA", "hashAlg": "SHA-256", "canonicalisation": "JCS", "keyRef": k, "value": "zSig"}
enf = "did:ais1:base:enclave-kadikoy-treasury-001#key-1"
base = {"aams": "0.2", "mandateId": root_m["mandateId"], "mandateHash": "sha256:4f1c",
        "attributeeRef": root_m["attributeeRef"], "agentRef": root_m["agentRef"],
        "controlRefs": ["ctl-pay-01"], "signature": sig(enf)}
a1 = dict(base, actRef="aas1:base:payagent-001:act-0101", attributionStatus="attributed", basis="within_mandate",
          determinedAt="2026-12-02T09:00:00Z", finalAt="2026-12-02T09:00:00Z")
a2 = dict(base, actRef="aas1:base:payagent-001:act-0102", attributionStatus="pending_adoption", basis="awaiting_adoption",
          determinedAt="2026-12-02T10:00:00Z")
a3 = dict(base, actRef="aas1:base:payagent-001:act-0102", attributionStatus="attributed", basis="adopted",
          determinedAt="2026-12-02T10:00:00Z", finalAt="2026-12-02T11:12:00Z",
          supersedes="aas1:base:payagent-001:act-0102#attribution-1",
          adoptions=[{"adopterRef": "did:ais1:sponsor:kadikoy-officer-treasury", "decision": "adopt", "at": "2026-12-02T10:41:00Z",
                      "signature": sig("did:ais1:sponsor:kadikoy-officer-treasury#key-1")},
                     {"adopterRef": "did:ais1:sponsor:kadikoy-officer-finance", "decision": "adopt", "at": "2026-12-02T11:12:00Z",
                      "signature": sig("did:ais1:sponsor:kadikoy-officer-finance#key-1")}])
a4 = dict(base, actRef="aas1:base:payagent-001:act-0103", attributionStatus="not_attributed", basis="over_limit",
          determinedAt="2026-12-02T12:00:00Z", finalAt="2026-12-02T12:00:00Z")
a5 = dict(base, mandateId=t3["mandateId"], attributeeRef=t3["attributeeRef"], agentRef=t3["agentRef"],
          actRef="aas1:base:operating-agent-001:act-0001", attributionStatus="attributed", basis="adopted",
          determinedAt="2026-12-03T09:00:00Z", finalAt="2026-12-03T09:30:00Z",
          supersedes="aas1:base:operating-agent-001:act-0001#attribution-1",
          adoptions=[{"adopterRef": "did:ais1:sponsor:example-parent-holdings", "adoptedThrough": "did:ais1:sponsor:holdings-director-01",
                      "decision": "adopt", "at": "2026-12-03T09:30:00Z", "signature": sig("did:ais1:sponsor:holdings-director-01#key-1")}])
for n, o in [("01-attributed-within-mandate.json", a1), ("02-pending-adoption.json", a2), ("03-attributed-on-adoption.json", a3),
             ("04-not-attributed-over-limit.json", a4), ("05-adopted-by-legal-person.json", a5)]:
    dump(att / n, o)
def badr(name, src, mutate):
    o = copy.deepcopy(src); mutate(o); dump(natt / name, o)
badr("pending-with-final.json", a2, lambda o: o.__setitem__("finalAt", "2026-12-02T10:30:00Z"))
badr("attributed-over-limit.json", a4, lambda o: o.__setitem__("attributionStatus", "attributed"))
badr("adopted-without-adoptions.json", a3, lambda o: o.pop("adoptions"))
badr("agent-adopts.json", a3, lambda o: o["adoptions"][0].__setitem__("adopterRef", "did:ais1:base:payagent-001"))
badr("adopted-through-agent.json", a5, lambda o: o["adoptions"][0].__setitem__("adoptedThrough", "did:ais1:base:holdings-agent-07"))
badr("final-without-finalat.json", a1, lambda o: o.pop("finalAt"))

print("examples written")
