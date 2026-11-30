# Contributing to AAMS-1

AAMS-1 is published CC0 by Kadikoy Limited. Contributions are dedicated to the public domain on the same terms.

## Comments on the specification

Open an issue with the label `comment` and state:

1. the section concerned (e.g. "section 7.1");
2. the problem, with a concrete Mandate or act that exposes it where possible;
3. the proposed change.

Comments received by 28 February 2027 are considered for v0.3. A disposition of each comment is published with the next version.

## Changes to the schema or examples

- `schemas/aams-1-mandate.schema.json` is normative. A change to it requires a matching change to the specification.
- `examples/` is generated from the worked examples in the specification by `tools/build_examples.py`. Edit the specification, then regenerate.
- Every new rule SHOULD come with a negative case in `examples/invalid/` that fails for that reason only.
- Pull requests MUST pass `python3 tools/validate.py .`, which runs in CI on every push and pull request.

## Implementations

A strong independent implementation is credited and linked. Where it exposes an interoperability defect, the fix is made by stating the minimum required property in the specification, not by adopting the implementation as the only conforming one.

## Terminology

An AI agent is not an agent in law. Contributions MUST NOT describe the agent as a delegate, appointee, or holder of authority, or the attributee as a principal. Use *attributee*, *agent*, *issuer*, *adopter* and *attributed*.
