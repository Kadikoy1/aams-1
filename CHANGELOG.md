# Changelog

## v0.2 — 29 November 2026

Title changed from *Agent Authority & Mandate Standard* to **Agent Attribution & Mandate Standard**. The acronym is unchanged.

### Changed — the model
- The Mandate is a statement of **attribution** by an attributee, not a grant of authority from a principal to an agent. Nothing is conferred on the agent.
- The specification contains no legal commentary or case citations; the effect of a Mandate in any jurisdiction is a matter for the applicable law.
- New section 5.6 on signing: a root Mandate is signed with a verification method on the attributee's AIS-1 Sponsor Card.
- Nested Mandates: the subordinate agent MUST be an AIS-1 Subordinate Operating Agent of the issuing agent.
- Section 3.2: every act tested against a Mandate receives an **attribution status** — `attributed` or `not_attributed` (final), `pending_adoption` (interim, always resolving). Distinct from Mandate status. Fixed once final.
- New section 5.5 and schema: the **Attribution Record**, carried in the act's AAS-1 record.
- New section 10, *What Attribution Reveals*.
- Tiers renamed: I Declared, II Accountable, III Constituted. Tier III rests on adoption by the attributee's own governing body; the form of resolution is not prescribed. No external regime is assumed.
- Adopters may be legal persons, adopting through a named natural person (`adoptedThrough`). An agent is never an adopter. Adoption is distinguished from third-party acceptance.

### Changed — properties
- P1 Delegated Authority → **P1 Identified Attributee**.
- P2 Scope Specificity now requires enumerated `purposes`.
- P4 Escalation Path → **P4 Adoption Path**.
- P5 On-Chain Verifiability → **P5 Independent Status Resolution**; expiry and `statusEndpoint` required.

### Changed — fields
- `grantorRef` / `granteeRef` → `attributeeRef` / `agentRef` / `issuerRef`.
- `approvalCondition` / `approvers` / `escalation` → `adoptionCondition` / `adopters` / `adoptionPath`.
- `validUntil` (nullable) → `notAfter` (required).
- Scope effects `permit` / `deny` → `attribute` / `exclude`.
- Limit amounts are decimal strings; `perAction` → `perAct`.
- Fallback `deny` → `decline`; `escalate_up` → `route_up`; `permit` → `attribute` (Tier I only).

### Added
- `purposes`, `revocationEffect` (const `"prospective"`), `statusEndpoint`, `anchor`, `resolutionRef`, `maxNestDepth` at Mandate level.
- `disclosure` and `nest` action classes.
- ACAS-1 section 9.1 mapping (section 9).
- Nested-Mandate rules: same attributee at every depth; issuing a nested Mandate is an attributed `nest` act.
- Mandate and Attribution Record schemas (JSON Schema 2020-12), five Mandates, five Attribution Records, nineteen negative cases, validator and CI workflow.

### Fixed
- Worked example: the hard per-payment limit equalled the adoption threshold, so no payment could ever be pending adoption. Hard ceiling is now USD 50,000; adoption applies between USD 10,000 and USD 50,000.

### Removed
- `accountabilityRef`. ACAS-1 no longer defines an Accountability Binding; the attributee is the answerable root.

## v0.1 — 12 July 2026

Initial release (agency framing). Superseded.
