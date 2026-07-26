# Case Study: Evidence-Producing AI Orchestration

## Problem

An AI workflow should not equate an HTTP 200 or non-empty string with success.
It must validate the request, service contract, provenance, and safety boundary,
then preserve why the output was accepted or rejected.

## Demonstrated controls

- prompt presence and length validation;
- approved mode allowlist;
- bounded HTTP timeout, serial batching, and limited retries;
- required `ok`, `read_only`, source ID, output, and SHA-256 fingerprint fields;
- separate input, service, and accepted evidence states;
- no direct database, shell, SSH, credential, or private-vendor node.

## Evidence

The structural validator inspects the exported JSON. Unit tests exercise the
mock service and validator. `scripts/generate_sample_evidence.py` produces a
standalone request/response/evidence artifact from synthetic data.
