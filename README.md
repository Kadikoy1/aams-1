# AAMS-1 — Agent Attribution & Mandate Standard

**v0.2 · Draft for public comment · comment closes 28 February 2027 · CC0**

AAMS-1 states, in advance and in machine-readable form, the extent to which the acts of an AI agent are attributed to a legal person.

The unit is the **Mandate**: a signed statement by an **attributee** that acts of a named agent — of stated classes, for stated purposes, within stated limits, until a stated time — are the attributee's own acts.

Every act tested against a Mandate receives an **attribution status**:

| Status | Kind | Meaning |
|---|---|---|
| `attributed` | Final | The act is the attributee's act |
| `pending_adoption` | Interim | Held until a named person adopts it; always resolves to one of the two final statuses |
| `not_attributed` | Final | The Mandate does not make it the attributee's act |

Once final, the status is fixed and carried in the act's AAS-1 record as an **Attribution Record**.

Nothing is conferred on the agent. An AI agent is not an agent in law, and AAMS-1 does not treat it as a delegate.

| | |
|---|---|
| Specification | [`AAMS-1_Specification_v0_2.md`](AAMS-1_Specification_v0_2.md) · [PDF](AAMS-1_Specification_v0_2.pdf) |
| Schemas | [`aams-1-mandate.schema.json`](schemas/aams-1-mandate.schema.json) · [`aams-1-attribution.schema.json`](schemas/aams-1-attribution.schema.json) (JSON Schema 2020-12) |
| Examples | [`examples/`](examples/) — five Mandates and five Attribution Records; [`examples/invalid/`](examples/invalid/) — nineteen that must be rejected |
| Website | [aams-1.org](https://aams-1.org) |
| Publisher | Kadikoy Limited, Bermuda (Reg. 202302362) |

## The five properties

| | Property | Requires |
|---|---|---|
| P1 | Identified Attributee | A named legal person holding an AIS-1 Sponsor Card; the same attributee at every depth of a chain |
| P2 | Scope Specificity | Enumerated action classes and purposes; default `exclude`; no wildcards |
| P3 | Threshold Determinism | Every limit and adoption condition is a predicate decidable from the records |
| P4 | Adoption Path | Named adopters (natural persons, or legal persons through a named natural person — never an agent), quorum, bounded timeout, non-attributing fallback at Tier II+ |
| P5 | Independent Status Resolution | Required expiry; status resolvable on-chain or via `statusEndpoint` without the issuer's cooperation |

## Tiers

- **I — Declared.** Self-declared by the attributee. Development and internal use.
- **II — Accountable.** Legal-person attributee with an active AIS-1 identity; AES-1 Tier II+ enforcement. Counterparty grade.
- **III — Constituted.** Tier II adopted by the attributee's own governing body, in the form of resolution it uses, and recorded with its constitutional documents.

## Rules the schema enforces by construction

A conforming Mandate cannot:

- name an agent as attributee or as adopter, or record an adoption made through an agent;
- omit an expiry or a purpose;
- use a wildcard purpose or qualifier;
- revoke retroactively (`revocationEffect` is fixed at `"prospective"`);
- at Tier II+, attribute by default or attribute an act on adoption timeout;
- attribute the `disclosure` class without enumerating ACAS-1 step types and audiences;
- record a pending act as final, or an over-limit act as attributed.

`tools/validate.py` additionally enforces the nested-Mandate rules (section 7) — same attributee as the parent, no widening, a parent that attributes the `nest` class — and checks that every adoption is by an adopter the Mandate names and reaches quorum.

## Stack

| Standard | Answers |
|---|---|
| AIS-1 | Who is the agent |
| AES-1 | Where it runs, and whether the operator can change the outcome |
| AAS-1 | What it did |
| ACAS-1 | What diligence it carries |
| ARS-1 | How value moves |
| AIVS-1 | What the work is worth |
| **AAMS-1** | **Whose act it is** |

An AAMS-1 Mandate attributing the `disclosure` class satisfies the five ACAS-1 disclosure-mandate properties (ACAS-1 section 9.1) and may be cited as an ACAS-1 `mandateRef`.

## Validate

```bash
pip install jsonschema
python3 tools/build_examples.py .   # regenerates examples/ from the specification
python3 tools/validate.py .
```

## Comment

Open an issue, use the form at [aams-1.org/#feedback](https://aams-1.org/#feedback), or email info@aiagentsservices.net. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

CC0 1.0 Universal. No rights reserved.
