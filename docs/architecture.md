# Architecture

The n8n workflow owns orchestration: request validation, branching, retries,
response validation, and the final evidence object. The mock service owns only
the synthetic response. This separation prevents vendor or model-specific logic
from consuming the entire workflow.

Every branch terminates explicitly:

- invalid input returns HTTP 400 with rejection evidence;
- invalid or failed service output returns HTTP 502 with validation evidence;
- accepted output returns HTTP 200 with source IDs, trace ID, model label,
  response fingerprint, and read-only posture.

The workflow imports inactive and contains no credential references. The service
URL is provided through an environment variable with a local Compose default.
