# Returns a structured JSON report of stale files and recently changed files

import os
import time
import json

def get_workspace_status(stale_threshold_mins=60):
    report = {
        "stale_files": [],
        "recently_changed": [],
        "git_status": ""
    }
    
    # 1. Find files
    for root, _, files in os.walk('.'):
        if '.git' in root or '.unsloth_attachments' in root:
            continue
        for name in files:
            path = os.path.join(root, name)
            try:
                mtime = os.path.getmtime(path)
                if (time.time() - mtime) > (stale_threshold_mins * 60):
                    report["stale_files"].append(path)
                else:
                    report["recently_changed"].append(path)
            except:
                continue
                
    return report

if __name__ == "__main__":
    print(json.dumps(get_workspace_status()))
