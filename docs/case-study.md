# Case study: turning workflow behavior into reviewable evidence

## Problem

A visual workflow export can look plausible while hiding weak validation,
implicit failure behavior, credentials, private endpoints, or unverifiable
claims about runtime behavior. A public portfolio needs stronger proof than a
large JSON file and an optimistic README.

## Approach

This demo reconstructs the strongest reusable patterns from operational n8n
work without copying private workflows:

- normalize at the boundary;
- allowlist modes and scenarios;
- propagate a trace ID;
- bind evidence to source IDs, revisions, and hashes;
- limit retries, timeouts, request size, response size, and source count;
- reject service output unless the complete contract passes;
- preserve n8n execution identity in terminal evidence;
- keep the workflow inactive in source control;
- generate runtime evidence from a local-only synthetic stack;
- scan the repository for credentials, private endpoints, tenant context, and
  private hostnames.

## Result

A reviewer can inspect the workflow, run it locally, see three deterministic
outcomes, validate the evidence JSON, and review CI without access to any private
system. The result is useful precisely because it proves the boundary, not
because it publishes an impressive quantity of confidential plumbing.

## Engineering tradeoffs

The repository favors explicit contracts over broad framework dependencies. The
mock service uses Python's standard library, while JSON Schema is used only for
public evidence validation. Runtime screenshots are rendered from sanitized JSON
rather than captured directly from the n8n UI, reducing the chance of leaking
instance metadata.

## Limitations

- the service is deterministic and synthetic;
- the workflow has no production credentials or write authority;
- performance, high availability, and external identity-provider behavior are
  outside this demo;
- runtime evidence proves this public workflow, not any private deployment.
