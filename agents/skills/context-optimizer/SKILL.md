---
name: context-optimizer
description: Use to suggest the most efficient quantization and context management strategies based on hardware constraints.
---

1. Evaluate the complexity and context requirements of the user's requested task.
2. Review the hardware constraints in `agents/AGENTS.md` (focus on RAM and TTFW).
3. Recommend a quantization level (e.g., Q4_K_M for general use, Q8_0 for precision, or MoE/Small models for speed) that balances performance with the 31GB RAM limit.
4. If the task requires large datasets, recommend using `python scripts/fetch_context.py` to maintain a light context.
5. Provide an "Optimization Strategy" summary including a recommended model config and estimated RAM impact.
6. **Completion Check**: Output a clear "Recommended Setup" block.