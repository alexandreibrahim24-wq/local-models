'''
Script that feeds a standard "stress test" prompt to local Unsloth server and logs the output to results/metrics,
this subfolder will contain CSV or JSON files with speed/quality stats

Metrics to track:
- Prompt processing speed (tokens per second)
- Generation speed (tokens per second)
- VRAM/RAM usage
- Context saturation (performance drop after 'x' tokens)

'''