# Exploring local AI models
My repository with findings and experiments for running local AI models on standard consumer laptops.

The development of the big AI labs' models over the last few years has been outstanding, but so has the progress in open-source AI models that can run locally. This repo is a compilation of my testing, experimenting, and findings with regards to training, fine-tuning, and deploying local AI on typical consumer hardware.

AI is a powerful tool that has become an integral part of the workspaces of many people over the last couple of years. Running specific local models for specific tasks is a great solution to avoid the concerns of data privacy, environmental impact, or even independency from AI companies with which certain people disagree.

## How I aim to do it

I installed Unsloth Studio (a desktop app that downloads and runs open-weight models, with llama.cpp inside) and I'm aiming to be able to run local models through either Powershell or the Claude Code CLI. Some reasons include:

1. Cost. Bulk work that burns a lot of tokens shouldn't carry a per-token bill.
2. Privacy. Material that would usually need to travel through cloud to OpenAI, Anthropic, Google, or whoever, can be read without leaving the PC.
3. Learning. I want to better understand running and training models, as well as grasping the overall architectures of Machine Learning.
4. Open-source AI. I advocate for open-source development, especially when it comes to AI, considering the potency of the technology.

Long term, I would like to run as much work as I can when using AI locally as opposed to using cloud providers.

### Jobs the local models should take

- Bulk, repeatable workspace work: scoring ICP candidates, drafting first emails, summarizing the ledger, reading saved site text.
- Short-term brainstorming or code development.
- Reading private material that shouldn't go to another party.

Out of scope for now: multi-file code edits, on-device training/fine-tuning, and anything that needs a more powerful cloud model's judgment.

### Hard limits if integrating with Claude Code CLI

These are requirements needed for models if using those as the brain for Claude Code.

| Limit | Value |
|---|---|
| Generation speed | at least 10 tokens a second |
| Time to first word on a Claude Code turn with the workspace loaded | under 60 seconds |
| Usable context | 64K tokens minimum (Claude Code requests here ran 34K to 41K, see the first finding below); 32K is not enough |

Claude Code sends a large system prompt and its tool definitions on every turn, and `/prime` loads a lot more, so a small context window fails before the model gets a chance.

### First finding from Unsloth's own logs (Claude Code CLI, 2026-11-24)

Unsloth keeps logs in `~/.unsloth/studio/logs/`. They show what Claude Code actually sent and what the server did:

- **Requests are bigger than the 32K floor.** In this workspace Claude Code's requests ran 34,528, 37,131, 37,147, 40,998 and 41,134 tokens. They failed against context sizes of 22,272 and 32,768 ("exceeds the available context size"). So 32K is not enough here. The minimum should be 64K, and the load grows as `CLAUDE.md` and the ledger grow. 
- **Gemma-4-26B-A4B (Q4_0, QAT) speeds on this PC:** generation 6.2 to 8.9 tokens a second (under the 10 floor), prompt processing about 55 to 122 tokens a second. At 110 tokens a second, a 40K-token Claude Code prompt takes about 6 minutes the first time. The 60-second first-word limit only holds when the cache reuses the start of the previous prompt.
- **Gemma setup in the log:** context 100,096, 4 slots (`n_seq_max` 4), prompt cache limit 1,716 MiB, KV cache not quantized, model weights 13.2 GB on the Vulkan device (the integrated GPU shares system RAM, about 18 GB visible to it).
- **Flash attention is partly off.** The log says it is "enabled", then reports that Flash Attention over K/V rows is assigned to the CPU and disabled (the Vulkan integrated GPU lacks support for it).
- **The launch path exists already:** `unsloth start claude` points Claude Code at the running Unsloth server, which passes Anthropic-format requests through to llama.cpp. The `claude-local` script may only need to wrap that with the right settings.

## Current hardware

Fixed for now: Intel Core Ultra 7 255U, 31 GB RAM shared with Windows, Intel integrated graphics, no Nvidia card. Unsloth's llama.cpp is build b12675 with the Vulkan backend.

Potential for purchasing an eGPU down the line for either small model training or large model deployment, both locally.

## Models tested so far

| Model | Type | Result | Measured |
|---|---|---|---|
| Qwen3.5-9B | dense | slow token generation, not ideal for volume work | not yet |
| Qwen2.5-Coder-3B | dense | context window too small for large code work | not yet |
| Inkling-2-Mini (GGUF, UD-IQ3_XXS) | mixture of experts | when testing with Claude Code, caching and context were not configured well | not yet |
| Gemma-4-26B-A4B | mixture of experts | fine at low context, fails at high context | 6 to 9 tokens a second generating, 55 to 122 prompt processing (Unsloth log, 2026-11-24) |

Why mixture of experts is the better option at the moment: only a few billion parameters are active per token, so generation is faster than a dense model of the same file size. All the weights still have to fit in RAM, which 31 GB allows for 26B-class models at 3 to 4 bits.

## Plan: fix the setup before trying new models

Tuning the two MoE models first is the next step. "Fails at high context" more likely points at memory or cache settings than a hard model limit. Each item below is **to verify** against current Unsloth and llama.cpp docs before trusting it:

- Context set to 64K in the server, with the model's own maximum checked.
- Quantized KV cache (the memory that grows with context) and flash attention on.
- Prompt-cache reuse in llama.cpp, so Claude Code's long fixed start of every prompt is not reprocessed each turn.
- Thinking mode off for bulk jobs.
- Claude Code settings that stop it changing the start of each prompt, which defeats caching.
- Confirm the server speaks the message format Claude Code expects.

## The `claude-local` launch

A PowerShell script that points Claude Code at the local server and sets the cache-friendly options for that one session. The normal `claude` command stays the cloud default, and the script never edits `~/.claude/settings.json`. Claude Code can't switch backends inside a running session, so local and cloud are separate launches.

## Training path

I plan to train on Google Colab (dedicated GPUs), export to GGUF and load the result in Unsloth Studio. Order:

1. Plumbing test: run a standard Unsloth Colab notebook end to end (train, export GGUF, load in Studio) with no workspace purpose, to prove the path works on this hardware.
2. Voice model: fine-tune a small model on some published LinkedIn posts to draft in my voice. Public data, easy to judge by eye.
3. Later: TBD

### The privacy line

Colab runs on Google's servers and Hugging Face is public by default. So private client data, prospect contact details or even HubSpot exports never go to Colab or Hugging Face. Training data is only public material (LinkedIn posts Alex published, public business websites), synthetic data, or the lab's fictional datasets. Private material is for local inference only.

- How a model's quality changes if an eGPU arrives.

