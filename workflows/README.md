# Public workflow export

`sanitized-ai-evidence-workflow.json` is the one canonical workflow for this
repository. One workflow with three explicit terminal branches is easier to
review than several nearly identical exports and makes branch coverage visible.

The export is committed with `active=false`. The disposable Compose stack
imports and activates it only inside the local demonstration volume.
