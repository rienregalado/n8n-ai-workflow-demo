# Optional raw UI screenshot checklist

The repository uses generated SVG proof cards by default because raw browser
screenshots can reveal account names, instance metadata, unrelated workflows,
local paths, and browser state.

When a reviewer specifically requires n8n UI screenshots, capture them only from
the disposable Compose instance in this repository.

Required frames:

1. workflow overview with only the synthetic workflow visible;
2. successful execution showing the accepted terminal node;
3. rejected execution showing either the input or service-contract rejection.

Before committing an image:

- crop browser chrome, bookmarks, notifications, and user menus;
- verify no email address, local path, public IP, hostname, or unrelated workflow
  is visible;
- verify the workflow name starts with `DEMO -`;
- verify the image contains no credential pane or environment value;
- run `python -m scripts.security_scan` afterward.

The JSON files in `evidence/runtime/` remain the authoritative runtime proof.
