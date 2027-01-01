# Training & Deploying Useful Local Agentic Models: Research Report & 3-Month Roadmap

> **Context:** Scoped to this repository's target hardware (**Intel Core Ultra 7 255U**, 31 GB shared RAM, Intel Integrated Graphics, Unsloth Studio / `llama.cpp` Vulkan), cloud training budget (**200 Google Colab Compute Units / month**), and privacy boundary (**only public or synthetic data leaves the local machine; private data stays strictly local at inference/RAG time**).

---

## 1. Executive Summary

Training and deploying genuinely useful, agentic local models on consumer laptop hardware is **feasible** when training compute is concentrated where it has the highest leverage:

1. **Post-training beats from-scratch pretraining by ~1,000×–10,000× per Compute Unit for agentic work.** The repository's Veritate 80M run (~2–3 CU on an L4) is valuable for learning transformer internals, QAT/ternary quantization, and interpretability. However, pretraining a model from scratch to the point where reliable tool calling and instruction following emerge requires **thousands of Colab CUs** (years of a 200 CU/month allowance). Spending the 200 CU/month budget on **QLoRA SFT + GRPO (reinforcement learning with verifiable rewards)** on top of strong open-weight models (3B–4B dense specialists and 26B–30B sparse MoEs) delivers immediate practical value.
2. **The #1 local bottleneck is not model intelligence—it is prompt-processing latency (TTFW).** Measurements in `results/metrics/benchmark.csv` show `Qwen2.5-Coder-3B` dropping from 176 t/s prefill at 4K context to **33.7 t/s at 32K context (10+ minutes TTFW)** because `cache_tokens = 0`. Enabling `llama.cpp` prompt-cache reuse (`--cache-reuse 256`), quantized KV cache (`q8_0`), Flash Attention, and `--jinja` must happen **before** any fine-tuning run.
3. **A 3-tier local model architecture fits comfortably in 31 GB RAM** and covers all four target workloads (coding/workspace agent, bulk workflows, multi-agent routing, and personal voice/private-data assistance) without forcing one slow model to handle every task.
4. **Baseline eval data in `results/metrics/evals.csv` identifies the highest-ROI first training run:** `Qwen2.5-Coder-3B` already scores **10/10** on `ledger_summary` and **9/10** on `candidate_scoring`, but only **4/10** on `email_drafting` (almost exclusively due to `[Placeholder]` brackets and word-limit violations). A single **2–4 CU** SFT + GRPO run on a Colab L4 can resolve these failure modes while baking in a target writing voice.
5. **Public Hugging Face datasets and custom synthetic data are complementary, not mutually exclusive.** Curated Hugging Face datasets (`xLAM`, `ToolACE`, `When2Call`, structured-JSON corpora) should be used for general tool-calling mechanics, realistic input seeds, and anti-forgetting replay mixes, while custom synthetic and public personal data are still required for exact workspace schemas, constraints, and writing style.

---

## 2. Where From-Scratch Training (Veritate) Stops Being Practical

The Veritate notebook (`notebooks/veritate_80m_chat50mb_colab.ipynb`) trains an 80M-parameter byte-level transformer (`vocab=256`, `SEQ_LEN=1024`) on `chat_50mb` (51.4 MB ≈ 51M bytes) for 2 epochs in ~20 minutes (~2–3 CU on an L4). Mapping out where this approach hits a compute wall prevents spending the 200 CU/month budget on low-ROI pretraining runs.

### The Compute Scaling Math
Standard transformer pretraining compute scales as $\text{FLOPs} \approx 6 \times N \times D$, where $N$ is parameter count and $D$ is training tokens. Even at the minimum **Chinchilla-optimal baseline** ($D \approx 20N$—far below modern overtrained SLMs like Qwen3 or Gemma, which train on 1T–15T+ tokens):

| Model Size ($N$) | Chinchilla Tokens ($D = 20N$) | Total FLOPs | Colab L4 Hours (~30% MFU) | Colab L4 Cost (~3.5–4.5 CU/hr) | Colab A100 Hours (~35% MFU) | Colab A100 Cost (~10–15 CU/hr) | Months of 200 CU Budget |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **80M** (`chat_50mb`, 2 ep) | ~103M bytes (~25M subwords) | $5.0 \times 10^{16}$ | ~0.35 hrs | **~1.5–2 CU** | ~0.1 hrs | ~1–1.5 CU | < 0.01 mo |
| **100M** (Chinchilla) | 2B tokens | $1.2 \times 10^{18}$ | ~13.5 hrs | **~47–61 CU** | ~3.2 hrs | **~32–48 CU** | ~0.25 mo |
| **500M** (Chinchilla) | 10B tokens | $3.0 \times 10^{19}$ | ~340 hrs | **~1,190–1,530 CU** | ~80 hrs | **~800–1,200 CU** | **4–6 months** |
| **1B** (Chinchilla) | 20B tokens | $1.2 \times 10^{20}$ | ~1,360 hrs | ~4,760+ CU | ~320 hrs | **~3,200–4,800 CU** | **16–24 months** |

### Two Additional Bottlenecks for Agentic From-Scratch Models
1. **Byte-level tokenization penalty:** Veritate's `vocab=256` design means each English word requires ~4–5 byte-tokens instead of ~1.3 subword tokens. At `SEQ_LEN=1024`, the model sees only ~200–250 words of context, and quadratic attention cost is **9×–16× higher per word** than with a standard subword tokenizer.
2. **Emergence threshold for tool calling:** Reliable JSON schema adherence, multi-step planning, and resistance to format drift generally emerge only in models **$\ge$ 1.5B–3B parameters** pretrained on **trillions of tokens** of code, reasoning, and instruction data. A 100M Chinchilla-trained model will still struggle to reliably follow multi-constraint email or tool-calling schemas.

### Verdict: Role of Veritate in This Lab
* **Keep Veritate for:** Mechanistic interpretability (Project MRI), learning architecture/QAT/ternary (BitNet b1.58) fundamentals, and **ultra-narrow toy/classification experiments** ($\le$ 100M params, e.g., a 10–15 CU benchmark comparing a tiny custom router against a fine-tuned `Qwen3-0.6B` router).
* **Use Post-Training (Unsloth QLoRA / GRPO) for:** Production workflows requiring reliable tool calling, coding, structured extraction, or personal writing style.

---

## 3. Colab 200 CU/Month Economics & Training Recipes

Google Colab does not publish fixed CU/hr tables, and rates fluctuate with demand, but observed burn rates are:

| GPU | VRAM | Native BF16 | Approx. Burn Rate | Hours per 200 CU | Best Role in This Workflow |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T4** | 16 GB | No | ~1.5–2.0 CU/hr | ~100–130 hrs | Avoid for training (slow fp16, no FlashAttn2, frequent OOMs). |
| **L4** | 24 GB | **Yes** | **~2.5–4.8 CU/hr** | **~45–60 hrs** | **Primary workhorse.** SFT & GRPO on 0.6B–8B dense; 4-bit QLoRA SFT on `Qwen3-30B-A3B`. |
| **A100** | 40 / 80 GB | **Yes** | **~10.0–15.0 CU/hr** | **~13–20 hrs** | **Heavy lifter.** `Gemma-4-26B-A4B` QLoRA (>40 GB VRAM), long-context GRPO rollouts, or fast 30B MoE runs. |
| **H100** | 80 GB | **Yes** | ~18.0+ CU/hr | ~10–11 hrs | Rarely needed unless running large multi-turn RL sweeps. |

### Post-Training Techniques Compared

| Method | What It Teaches | Data Needed | Typical L4 / A100 Cost | Best Use Case Here |
| :--- | :--- | :--- | :--- | :--- |
| **QLoRA SFT** (Supervised Fine-Tuning) | Format, tone/voice, workspace conventions, tool-call syntax | 200–2,000 clean `(prompt, response)` pairs | **1–4 CU** (3B–4B on L4)<br>**8–20 CU** (26B–30B MoE on L4/A100) | Personal LinkedIn/email voice, strict JSON templates, workspace command syntax (`AGENTS.md`). |
| **GRPO** (Group Relative Policy Optimization) | Verifiable correctness, constraint adherence, concise tool calling | 100–500 prompts + **Python reward functions** (no gold answers required) | **3–8 CU** (3B–4B on L4)<br>**15–35 CU** (MoE on A100) | Fixing `email_drafting` (reward = no `[` placeholders + word limit + required facts), valid JSON/tool execution, reducing verbose rambling. |
| **SFT $\rightarrow$ GRPO Pipeline** | First teaches target style/format, then sharpens reliability via RL | 300–1,000 SFT pairs + 200–500 RL prompts | **5–12 CU** (3B–4B on L4) | **Recommended recipe** for specialized task agents and tool-calling agents. |

> **Why GRPO fits this repository:** Deterministic evaluators already exist in `tests/run_evals.py` (`json_field`, `not_contains`, `max_words`, required facts). Those exact Python checks can be reused directly inside Unsloth + TRL `GRPOTrainer` as programmatic reward functions.

---

## 4. Hardware Reality Check & Local Deployment Architecture

### Target Machine: Intel Core Ultra 7 255U (Arrow Lake-U)
* **Compute:** 12 cores / 14 threads (2P + 8E + 2LPE), 15W nominal TDP, 4-core Xe-LPG integrated GPU, Gen3 NPU (**12–13 INT8 TOPS**).
* **Memory:** 31 GB shared RAM (dual-channel DDR5-6400 / LPDDR5X-8400; theoretical peak ~102–134 GB/s, effective sustained Vulkan/iGPU bandwidth under 15W TDP is roughly ~30–40 GB/s).
* **Performance characteristics:**
  * **Generation speed** is memory-bandwidth bound: $\text{tok/s} \approx \frac{\text{Effective BW}}{\text{Active Weights (GB)}}$.
    * Dense 3B–4B at Q4 (~2.0–2.6 GB active) $\rightarrow$ **12–18 t/s** (meets the $\ge$ 10 t/s target).
    * Sparse MoE 26B–30B with 3B–4B active at Q4 (~2.5–3.0 GB active + router overhead) $\rightarrow$ **6–12 t/s** (`Qwen3-Coder-30B-A3B` has ~3B active vs. Gemma 4's ~4B active, giving it a slight speed edge).
    * Dense 9B+ at Q4 (~5.5+ GB active) $\rightarrow$ **4–5 t/s** (too slow for interactive agent loops, as measured on `Qwen3.5-9B`).
  * **Prompt processing (prefill)** is compute-bound on the 4-core iGPU and scales quadratically with uncached context length. Without KV prompt caching, a 20K–40K token IDE turn takes **5–10+ minutes**.

### Mandatory Runtime Fixes (Before Training Anything)
Complete the `target-64k` checklist in `README.md` and `models/registry.md` first. `llama-server` (or Unsloth Studio equivalent) launch flags for agentic MoEs must include:

```bash
llama-server \
  -m <model.gguf> \
  --ctx-size 65536 \
  --flash-attn on \
  --cache-type-k q8_0 --cache-type-v q8_0 \
  --cache-reuse 256 \
  --jinja
```

1. **`--cache-reuse 256`:** Reuses the KV cache for matching prompt prefixes across turns. In an IDE/CLI loop where the system prompt and repository map stay fixed, this turns a 10-minute prefill into a **few-second delta prefill**.
2. **`--cache-type-k q8_0 --cache-type-v q8_0` + `--flash-attn on`:** Cuts 64K KV-cache RAM roughly in half so a 16–19 GB Q4 MoE + 64K context fits inside 31 GB RAM without Windows paging to SSD.
3. **`--jinja`:** Required for accurate native tool-calling templates on Qwen3 and Gemma 4.
4. **Prompt-prefix discipline:** Avoid injecting volatile timestamps or changing file listings at the *top* of the system prompt—place static instructions and the manifest first and dynamic context last so `--cache-reuse` hits every turn.

### The 3-Tier Local Agent Architecture (Fits in 31 GB RAM)

Rather than relying on one large model for every job, route tasks across three specialized GGUF tiers:

| Tier | Recommended Base Model | Quant & RAM Footprint | Target Speed (255U Laptop) | Workloads | Colab Training Path |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Tier 1: Fast Bulk & Voice Specialist** | **Qwen3-4B** *(or Qwen2.5-Coder-3B)* | `Q4_K_M` (~2.6 GB + ~1 GB KV at 8K–16K) | **12–16 t/s gen**<br>Fast prefill | Bulk candidate scoring, email drafting in a personal voice, ledger/doc summarization, structured JSON extraction. | **Colab L4** (6–9 GB VRAM). QLoRA SFT + GRPO (**2–6 CU/run**). |
| **Tier 2: Main Agentic & Coding Brain** | **Qwen3-Coder-30B-A3B** *(primary for coding/tools)* or **Gemma-4-26B-A4B** *(strong general reasoning)* | `UD-Q4_K_XL` / `Q4_K_M` (~16–19 GB + ~4–6 GB q8_0 KV at 64K) | **7–11 t/s gen**<br>< 30s TTFW with cache reuse | IDE/CLI coding agent (Claude Code, Roo Code, `unsloth_cli.ps1`), multi-step tool calling, complex private-doc synthesis. | **Qwen3-30B-A3B:** L4 (~18–24 GB VRAM) or A100.<br>**Gemma-4-26B-A4B:** A100 (>40 GB VRAM). |
| **Tier 3: Micro-Router & Triage** | **Qwen3-0.6B** or **Qwen3-1.7B** *(plus optional Veritate 80M comparison)* | `Q8_0` / `Q4_K_M` (~0.6–1.2 GB) | **30–60+ t/s**<br>< 1s TTFW | Routing requests to Tier 1 vs. Tier 2 vs. `fetch_context.py` RAG, quick intent classification, pre-filtering bulk inputs. | **Colab L4** (< 4 GB VRAM). SFT/GRPO (**1–2 CU/run**). |

> **RAM Management Note:** Tier 1 + Tier 3 can run concurrently (~4 GB total) for bulk pipelines, while Tier 2 should be loaded solo (~22–25 GB total) for deep coding sessions. Avoid keeping both Tier 1 and Tier 2 loaded at 64K context simultaneously.

---

## 5. Training Data Strategy: Public (Hugging Face) vs. Synthetic Data & Privacy

Because **no private data may ever leave the local machine** for Colab or Hugging Face, training data must maintain a strict boundary between **behavior (trained on Colab using public/synthetic data)** and **private facts (injected locally at inference/RAG time)**.

### When to Use Public Hugging Face Datasets vs. Custom Synthetic Data

Public datasets on Hugging Face are highly valuable—**not as a total replacement for synthetic data, but as the foundation for general agentic mechanics, realistic input seeds, and anti-forgetting regularization.**

| Use Case | Public HF Datasets Helpful? | Recommended Public Datasets | Where Custom Synthetic / Public Personal Data Is Still Required |
| :--- | :--- | :--- | :--- |
| **General Tool Calling & Multi-Turn Agents** | **Yes — High value** | `Salesforce/xlam-function-calling-60k` (single & parallel calls)<br>`Team-ACE/ToolACE` (multi-turn dependencies)<br>`NousResearch/hermes-function-calling-v1` (strict XML/JSON)<br>`nvidia/When2Call` (deciding *when* to call a tool vs. answer directly)<br>`glaiveai/glaive-function-calling-v2` (multi-turn tool chat) | Teaching workspace-specific conventions (`AGENTS.md`, `scripts/benchmark.py`, `tests/run_evals.py`) and concise, low-verbosity responses tailored to slow local generation. |
| **Structured JSON Extraction & Classification** | **Yes — Medium/High value** | `Arun63/sharegpt-structured-output-json`<br>`jason23322/high-accuracy-email-classifier` | Enforcing exact workspace schemas (e.g., `candidate_scoring.jsonl` score ranges and keys) and edge-case rubrics. |
| **Email Drafting & Bulk Workflows** | **Partially — Best as input seeds** | Enron email corpora (e.g., `LLM-PBE/enron-email`) for realistic corporate thread inputs | Public email datasets are noisy/outdated in style and do not enforce strict constraints (zero `[Placeholder]` brackets, strict word ceilings). Synthetic outputs + GRPO rewards are needed. |
| **Personal Voice & Style** | **No** | None (public datasets cannot represent an individual's voice) | Public personal writing (e.g., public LinkedIn posts, articles, anonymized templates) back-translated into `(instruction, output)` pairs. |

### Two Pitfalls When Using Public Hugging Face Datasets
1. **Chat-template mismatch:** Mixing raw datasets with different tool-calling formats (e.g., Hermes `<tools>` XML vs. xLAM JSON vs. Qwen3 native Jinja format) without normalizing every record to the target model's exact chat template will *degrade* tool calling. Always convert public datasets into the target model's native template before training.
2. **Base-model regression:** Modern 2025–2026 bases (Qwen3, Gemma 4) were already heavily post-trained on clean instruction and function-calling corpora. Blindly fine-tuning on older or noisy public datasets (like raw Enron text or unfiltered Glaive v2) can regress baseline quality. Filter aggressively and always compare against the baseline in `tests/run_evals.py`.

### Recommended Hybrid Data Mixes
* **Tier 1 (Bulk Workflows + Voice Specialist):** **70–80%** custom synthetic examples (built from `tests/evals/` schemas + public personal writing) + **20–30%** filtered public HF structured-output/instruction replay data (prevents catastrophic forgetting and overfitting on small 3B–4B models).
* **Tier 2 (Agentic & Coding Brain):** **60–70%** curated, template-normalized public HF agentic data (`xLAM-60k`, `ToolACE`, `nvidia/When2Call`) + **30–40%** custom synthetic workspace trajectories (`AGENTS.md`, local script invocations, concise tool loops).
* **Private Documents:** Never uploaded to Colab or Hugging Face. Accessed strictly locally via `scripts/fetch_context.py` or local MCP/file tools at inference time.

---

## 6. Hardware Extensions: Intel NPU/OpenVINO & eGPU Thresholds

### Intel NPU (12–13 TOPS) & OpenVINO GenAI
* **Where it helps:** Running tiny, always-on models (`Qwen3-0.6B` router, local embedding models for `fetch_context.py` RAG, or speech-to-text) via OpenVINO `-device NPU` keeps the CPU/iGPU free and reduces power draw.
* **Where it does not help:** At 12–13 INT8 TOPS, the 255U's NPU cannot replace `llama.cpp` Vulkan for 26B–30B MoE models or 64K agentic contexts. `llama.cpp` (Vulkan) remains the primary inference engine.

### When an eGPU Upgrade Actually Pays Off
The laptop's two hard ceilings are **iGPU prefill compute** and **~30–40 GB/s effective memory bandwidth**. An eGPU (over Thunderbolt 4 / USB4) changes the performance profile at two clear thresholds:

| eGPU Tier | Example Cards | Local Inference Impact | Local Training Impact |
| :--- | :--- | :--- | :--- |
| **Threshold 1: 16 GB VRAM** | RTX 4060 Ti 16GB / RTX 5060 Ti 16GB | **10×–20× faster prompt prefill** (32K context drops from 10 min to ~15–30s); 7B–14B dense models hit 30–50+ t/s; MoEs run with attention on GPU + experts in RAM (`-ot`). | Enables **local private-data QLoRA** on 3B–8B models—unlocking private-data fine-tuning without ever using cloud GPUs. |
| **Threshold 2: 24 GB VRAM** | Used RTX 3090 / RTX 4090 | Fits `Qwen3-Coder-30B-A3B` or `Gemma-4-26B-A4B` (Q4 + 64K q8_0 KV) mostly/fully in VRAM $\rightarrow$ **50–80+ t/s** and near-instant prefill. | Enables local QLoRA on 14B dense and 30B MoE models; reduces or eliminates Colab dependency. |

*Note:* Thunderbolt 4 (~3–4 GB/s) only slows initial model *loading* by a few seconds; once weights are resident in eGPU VRAM, token generation runs at full GPU memory bandwidth (300–1,000 GB/s). **Recommendation:** Defer any eGPU purchase until after Month 1–2 once post-optimization (`--cache-reuse`, `q8_0` KV) TTFW has been measured on real workflows.

---

## 7. Concrete 3-Month Phased Roadmap (200 CU / Month)

Every phase follows `agents/AGENTS.md` rigor: **baseline first $\rightarrow$ change one variable $\rightarrow$ measure with `scripts/benchmark.py` and `tests/run_evals.py` $\rightarrow$ log in `models/registry.md` and `LEDGER.md`.**

### Month 1: Runtime Unlocks, Plumbing & First Production Specialist
**Budget:** ~40–60 CU used (leaving ~140+ CU buffer for iteration)

* **Week 1 (0 CU — Local Baseline & Runtime Fixes):**
  1. Launch `Gemma-4-26B-A4B` with `target-64k` flags (`-c 65536 --cache-type-k q8_0 --cache-type-v q8_0 -fa on --cache-reuse 256 --jinja`).
  2. Download and register **`Qwen3-4B` (Q4_K_M)** and **`Qwen3-Coder-30B-A3B` (UD-Q4_K_XL / Q4_K_M)** in `models/registry.md`.
  3. Run `python scripts/benchmark.py --label target-64k --contexts 4096,16384,32768,65536` and `python tests/run_evals.py --label target-64k` across all three models to establish true post-optimization baselines.
* **Week 2 (~5–10 CU — Colab L4 Plumbing Test):**
  1. Create `notebooks/unsloth_qwen3_4b_plumbing.ipynb`: load `unsloth/Qwen3-4B-unsloth-bnb-4bit`, run a 50-step QLoRA smoke test, export `Q4_K_M` GGUF to Google Drive, load locally in Unsloth Studio, and verify with `run_evals.py`.
* **Week 3–4 (~30–45 CU — Colab L4: Tier 1 Bulk + Voice Specialist):**
  1. Build a hybrid dataset in `data/synthetic/` (git-ignored): ~600–800 custom synthetic examples covering `email_drafting` (zero placeholders, strict word limits), `candidate_scoring` (strict JSON), `ledger_summary`, and public LinkedIn posts for voice, mixed with ~200–300 filtered structured-output replay examples from Hugging Face (`Arun63/sharegpt-structured-output-json`).
  2. Run **Stage 1 (QLoRA SFT, ~2–3 epochs, ~4–6 CU)** on `Qwen3-4B` (or `Qwen2.5-Coder-3B`).
  3. Run **Stage 2 (GRPO with `run_evals.py`-style reward functions, ~10–15 CU)** to lock in format/constraint compliance.
  4. Export GGUF, register as `tier1-specialist-v1`, and benchmark. **Success criteria:** `email_drafting` $\ge$ 9/10 (up from 4/10), `candidate_scoring` 10/10, `ledger_summary` 10/10, generation $\ge$ 12 t/s.

### Month 2: Agentic Tool-Calling & Coding Brain (Tier 2)
**Budget:** ~100–130 CU used

* **Week 5–6 (~20–30 CU — Eval Suite & Hybrid Tool Trajectories):**
  1. Add a new golden eval suite `tests/evals/tool_calling.jsonl` (15–20 cases testing valid tool schemas, multi-step file/script tool calls, and adherence to `AGENTS.md` constraints) and baseline Tier 2 models on it.
  2. Curate a 1,000–2,000 example hybrid tool-calling dataset: 60–70% template-normalized public HF data (`Salesforce/xlam-function-calling-60k`, `Team-ACE/ToolACE`, `nvidia/When2Call`) + 30–40% synthetic workspace trajectories (`prime`, `benchmark.py`, `run_evals.py`, git/file edits).
* **Week 7–8 (~80–100 CU — Colab L4/A100: Fine-Tune Tier 2 MoE):**
  1. Fine-tune **`Qwen3-Coder-30B-A3B`** (QLoRA SFT on L4/A100: ~15–25 CU) or **`Gemma-4-26B-A4B`** (A100: ~25–40 CU) on the hybrid tool-calling dataset.
  2. Run targeted **GRPO** (~40–50 CU on A100) rewarding: (a) valid tool-call syntax, (b) correct tool arguments, and (c) **conciseness** (penalizing bloated preambles so local generation finishes faster).
  3. Export `Q4_K_M` / `UD-Q4_K_XL` GGUF, register as `tier2-agent-v1`, and test live inside `scripts/unsloth_cli.ps1` and Claude Code / VS Code. **Success criteria:** $\ge$ 90% on `tool_calling.jsonl`, TTFW < 60s on cached 32K–64K turns.

### Month 3: Multi-Agent Routing, Local RAG & Veritate Boundary Benchmark
**Budget:** ~80–120 CU used

* **Week 9–10 (~25–40 CU — Tier 3 Micro-Router + Veritate Comparison):**
  1. Generate 500 synthetic routing examples (`bulk_email`, `candidate_score`, `ledger_qa`, `code_agent`, `private_rag`) seeded with realistic public inputs.
  2. Fine-tune **`Qwen3-0.6B`** on L4 (~2–3 CU) as `tier3-router-v1`.
  3. *(Optional Empirical Benchmark, ~10–15 CU on L4)*: Train a **Veritate 80M** model on the exact same routing task and compare accuracy, latency, and CU cost side-by-side in `results/metrics/model-matrix.md` to document the from-scratch vs. post-trained frontier with first-hand measurements.
* **Week 11–12 (~55–80 CU — Real-World Flywheel & Hardware Decision):**
  1. Wire `tier3-router-v1` + `scripts/fetch_context.py` + `tier1-specialist-v1` + `tier2-agent-v1` into daily workflows.
  2. Harvest real failure modes locally, anonymize/synthesize into new eval cases and training pairs, and run a v2 GRPO refresh (~30–50 CU).
  3. Review 3 months of `benchmark.csv` and `evals.csv` data to determine whether cached TTFW and generation speeds meet daily needs or justify a 16 GB / 24 GB eGPU upgrade.

---

## 8. Immediate Next Actions (Week 1, 0 Colab CU)

1. **Refresh the stale workspace manifest:** run `python scripts/build_manifest.py` (flagged as `STALE` by `prime_prep.py`).
2. **Test `target-64k` flags locally** on `Gemma-4-26B-A4B` (and optionally pull `Qwen3-4B` + `Qwen3-Coder-30B-A3B`) and run `scripts/benchmark.py` + `tests/run_evals.py`.
3. **Inspect the `email_drafting` failures** in `results/metrics/evals.csv` to design the first Month 1 hybrid dataset and GRPO reward script.
