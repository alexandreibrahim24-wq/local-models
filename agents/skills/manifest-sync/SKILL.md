---
name: manifest-sync
description: Use to synchronize the workspace manifest with the current file system structure. 
---

1. Identify any recent additions, removals, or renames in the workspace (models, data, scripts, etc.).
2. Execute `python scripts/build_manifest.py`.
3. Verify that `docs/workspace-manifest.json` has been updated and correctly reflects the current directory structure.
4. **Completion Check**: Confirm that the manifest file is up-to-date.