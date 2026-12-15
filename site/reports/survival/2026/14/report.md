# Survival Report #14 — 2026-12-14

Counts of surviving lines from AI-tagged commits in 58 open-source repositories, measured with causari 0.5.0, method v6. Counts, not grades: no rank, no verdict; rows are alphabetical.

Page: https://causari.dev/reports/survival/2026/14/  
Data: https://causari.dev/reports/survival/2026/14/report.json  
Feed: https://causari.dev/reports/survival/feed.xml  
Licence: CC-BY-4.0  
DOI: https://doi.org/10.5281/zenodo.25221048  

## Aggregate

22,141,005 of 44,530,206 lines introduced by 85,091 AI-tagged commits in 58 open-source repositories are still at HEAD (49.7 %). 95 % interval over the sampled repositories: 38.2 % to 65.8 %.

- Repositories aggregated: 58
- Commits in those repositories (no merges): 843,522
- AI-tagged (VERIFIED) commits: 85,091
- Lines introduced by them: 44,530,206
- Still attributed to them at HEAD: 22,141,005
- Line-weighted ratio: 49.7 %
- 95 % bootstrap interval over the sampled repositories: 38.2 % to 65.8 %
- Median of per-repository capped ratios: 73.3 %
- 95 % bootstrap interval on that median: 68.7 % to 76.6 %

95 % percentile interval from 2000 bootstrap resamples of the 58 aggregated repositories (with replacement, seed 14). It describes the sampled repositories, not all AI-assisted code, and not the repositories not in this sample.


## Baseline: the same repositories' untagged lines, in the matched age windows

gap = AI-tagged line-weighted survival minus untagged survival re-weighted to the age mix of the AI-tagged lines of the same repository, over age windows where both cohorts hold at least 5 commits, computed inside each repository; untagged = commits with no machine-readable AI signal (human-written, inline-completed and untagged-agent code alike); age = commit date to HEAD date. A negative gap means AI-tagged lines survive less than untagged lines in the matched age windows of the same repository.

- Repositories with an age-matched gap: 57 of 58 with a baseline
- Median gap across them: +2.5 pts
- 95 % bootstrap interval on that median: -0.3 pts to +6.4 pts
- Gaps below zero: 22 · above zero: 35
- Cleared or rewritten (more than 50% of the repository's commits predate the oldest line still at HEAD): OpenHands/OpenHands. Nothing from before that date survives in them, tagged or not; their rows measure the rewrite as much as the code.

Age windows, counts summed across the repositories with a baseline, one row per age window; one large repository can dominate a window, so no gap is computed from these rows: the gap is computed inside each repository and only its median crosses repositories.

| Line age | AI-tagged commits | AI-tagged lines | Still at HEAD | AI-tagged | Untagged commits | Untagged lines | Still at HEAD | Untagged |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0–30 d | 6,953 | 4,511,934 | 3,376,729 | 74.8 % | 27,111 | 58,044,319 | 53,943,396 | 92.9 % |
| 30–90 d | 26,281 | 14,057,984 | 9,106,355 | 64.8 % | 45,573 | 44,580,232 | 35,463,387 | 79.5 % |
| 90–180 d | 17,721 | 11,299,214 | 3,732,023 | 33.0 % | 55,543 | 64,702,743 | 45,882,201 | 70.9 % |
| 180–365 d | 19,279 | 12,848,321 | 5,108,588 | 39.8 % | 89,990 | 28,300,381 | 12,393,462 | 43.8 % |
| 365–730 d | 11,670 | 1,722,223 | 784,341 | 45.5 % | 128,229 | 22,432,507 | 10,151,764 | 45.3 % |
| 730+ d | 3,187 | 90,530 | 32,969 | 36.4 % | 411,746 | 79,171,008 | 18,161,194 | 22.9 % |

## Repositories (alphabetical)

| Repository | Commits | AI-tagged | Introduced | Still at HEAD | Line-weighted | Capped | Median per commit | Largest commit | Untagged, matched windows | Gap | Reproduce |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Aider-AI/aider | 12,461 | 11,156 | 374,687 | 234,788 | 62.7 % | 41.6 % | 32.4 % | 27 % | 52.7 % | +10.0 pts | `re audit Aider-AI/aider --json` |
| airbytehq/airbyte | 57,373 | 3,462 | 1,351,259 | 588,484 | 43.6 % | 74.6 % | 84.1 % | 37 % | 29.6 % | +13.9 pts | `re audit airbytehq/airbyte --json` |
| anthropics/anthropic-sdk-python | 2,027 | 81 | 23,682 | 19,831 | 83.7 % | 76.7 % | 80.4 % | 59 % | 87.1 % | -3.2 pts | `re audit anthropics/anthropic-sdk-python --json` |
| anthropics/anthropic-sdk-typescript | 1,963 | 97 | 33,286 | 28,695 | 86.2 % | 82.2 % | 92.1 % | 47 % | 84.7 % | +2.5 pts | `re audit anthropics/anthropic-sdk-typescript --json` |
| anthropics/claude-code | 1,130 | 85 | 32,168 | 1,818 | 5.7 % | 20.2 % | 2.7 % | 68 % | 56.6 % | -51.0 pts | `re audit anthropics/claude-code --json` |
| apache/fluss | 2,600 | 105 | 52,848 | 44,459 | 84.1 % | 83.4 % | 87.5 % | 6 % | 82.1 % | +2.0 pts | `re audit apache/fluss --json` |
| apache/spark | 50,064 | 19 | 1,379 | 1,148 | 83.2 % | 83.2 % | 94.1 % | 19 % | 78.7 % | +10.7 pts | `re audit apache/spark --json` |
| apache/texera | 7,711 | 661 | 265,210 | 199,325 | 75.2 % | 77.4 % | 84.0 % | 7 % | 73.7 % | +1.4 pts | `re audit apache/texera --json` |
| BerriAI/litellm | 49,612 | 8,211 | 3,438,035 | 2,288,426 | 66.6 % | 70.4 % | 70.4 % | 2 % | 65.7 % | +0.8 pts | `re audit BerriAI/litellm --json` |
| browser-use/browser-use | 7,688 | 869 | 63,471 | 36,493 | 57.5 % | 58.1 % | 75.0 % | 6 % | 8.1 % | +49.4 pts | `re audit browser-use/browser-use --json` |
| cfug/flutter.cn | 10,798 | 170 | 73,788 | 57,908 | 78.5 % | 74.0 % | 85.7 % | 44 % | 61.6 % | +16.5 pts | `re audit cfug/flutter.cn --json` |
| cline/cline | 7,715 | 167 | 122,957 | 87,156 | 70.9 % | 70.5 % | 73.0 % | 11 % | 56.6 % | +14.2 pts | `re audit cline/cline --json` |
| cloudflare/workers-sdk | 9,190 | 261 | 113,338 | 87,532 | 77.2 % | 76.5 % | 73.4 % | 6 % | 71.8 % | +5.5 pts | `re audit cloudflare/workers-sdk --json` |
| continuedev/continue | 16,266 | 228 | 27,756 | 17,961 | 64.7 % | 63.4 % | 66.8 % | 11 % | 57.7 % | +7.0 pts | `re audit continuedev/continue --json` |
| cozystack/cozystack | 6,622 | 3,841 | 875,273 | 657,292 | 75.1 % | 77.0 % | 83.6 % | 4 % | 79.9 % | -4.8 pts | `re audit cozystack/cozystack --json` |
| crewAIInc/crewAI | 3,291 | 380 | 3,436,427 | 232,609 | 6.8 % | 83.4 % | 90.9 % | 94 % | 78.0 % | -71.2 pts | `re audit crewAIInc/crewAI --json` |
| croviatrust/causari | 321 | 17 | 6,412 | 4,948 | 77.2 % | 77.2 % | 93.2 % | 24 % | 99.5 % | -21.9 pts | `re audit croviatrust/causari --json` |
| danny-avila/LibreChat | 8,118 | 97 | 85,791 | 77,592 | 90.4 % | 87.7 % | 83.2 % | 24 % | 84.0 % | +6.4 pts | `re audit danny-avila/LibreChat --json` |
| fastrepl/anarlog | 10,585 | 1,560 | 870,373 | 235,029 | 27.0 % | 20.8 % | 0.0 % | 14 % | 21.4 % | +5.7 pts | `re audit fastrepl/anarlog --json` |
| flutter/flutter | 90,819 | 168 | 87,462 | 17,811 | 20.4 % | 60.2 % | 79.9 % | 38 % | 39.8 % | -19.4 pts | `re audit flutter/flutter --json` |
| flutter/website | 8,742 | 163 | 52,813 | 44,374 | 84.0 % | 79.1 % | 87.5 % | 62 % | 63.2 % | +20.8 pts | `re audit flutter/website --json` |
| ghostty-org/ghostty | 14,343 | 133 | 12,223 | 8,440 | 69.1 % | 68.4 % | 74.7 % | 17 % | 64.2 % | +4.9 pts | `re audit ghostty-org/ghostty --json` |
| github/gh-aw-mcpg | 6,639 | 5,985 | 539,555 | 297,119 | 55.1 % | 61.4 % | 68.4 % | 3 % | 41.8 % | +13.2 pts | `re audit github/gh-aw-mcpg --json` |
| google-gemini/gemini-cli | 6,669 | 354 | 76,440 | 50,001 | 65.4 % | 64.1 % | 64.5 % | 4 % | 72.3 % | -6.9 pts | `re audit google-gemini/gemini-cli --json` |
| google/sam | 2,347 | 42 | 265 | 98 | 37.0 % | 43.4 % | 0.0 % | 66 % | 31.0 % | +5.7 pts | `re audit google/sam --json` |
| GoogleCloudPlatform/scion | 9,737 | 88 | 25,255 | 20,438 | 80.9 % | 72.6 % | 72.7 % | 34 % | 81.4 % | -0.7 pts | `re audit GoogleCloudPlatform/scion --json` |
| jdubois/boot-ui | 2,580 | 2,043 | 1,479,002 | 1,087,974 | 73.6 % | 79.1 % | 81.9 % | 8 % | 75.5 % | -1.9 pts | `re audit jdubois/boot-ui --json` |
| langchain-ai/langchain | 17,298 | 43 | 7,289 | 5,360 | 73.5 % | 69.3 % | 84.8 % | 24 % | 54.4 % | +15.6 pts | `re audit langchain-ai/langchain --json` |
| langgenius/dify | 16,246 | 769 | 1,394,818 | 877,268 | 62.9 % | 47.6 % | 50.0 % | 23 % | 52.6 % | +10.3 pts | `re audit langgenius/dify --json` |
| lidge-ai/cli-jaw | 5,764 | 1,361 | 445,819 | 195,578 | 43.9 % | 74.5 % | 66.7 % | 47 % | 64.5 % | -20.7 pts | `re audit lidge-ai/cli-jaw --json` |
| lidge-ai/ima2-gen | 2,952 | 455 | 127,661 | 46,438 | 36.4 % | 52.5 % | 59.0 % | 19 % | 73.1 % | -36.7 pts | `re audit lidge-ai/ima2-gen --json` |
| lobehub/lobe-chat | 17,493 | 3,900 | 4,974,039 | 2,370,311 | 47.7 % | 67.0 % | 80.0 % | 7 % | 55.1 % | -7.4 pts | `re audit lobehub/lobe-chat --json` |
| managarm/managarm | 7,587 | 1,629 | 98,129 | 75,758 | 77.2 % | 77.2 % | 88.5 % | 3 % | 77.7 % | -0.5 pts | `re audit managarm/managarm --json` |
| mem0ai/mem0 | 2,662 | 96 | 37,099 | 23,865 | 64.3 % | 64.5 % | 82.8 % | 9 % | 68.1 % | -3.6 pts | `re audit mem0ai/mem0 --json` |
| microsoft/BCApps | 5,049 | 1,133 | 738,567 | 625,840 | 84.7 % | 80.2 % | 85.4 % | 15 % | 82.2 % | +2.5 pts | `re audit microsoft/BCApps --json` |
| microsoft/vscode-copilot-chat | 3,713 | 336 | 995,871 | 938,654 | 94.3 % | 69.0 % | 76.3 % | 88 % | 55.7 % | +38.6 pts | `re audit microsoft/vscode-copilot-chat --json` |
| NovaSky-AI/SkyRL | 1,533 | 565 | 212,655 | 172,129 | 80.9 % | 80.1 % | 85.8 % | 3 % | 59.8 % | +19.8 pts | `re audit NovaSky-AI/SkyRL --json` |
| NVIDIA-NeMo/Switchyard | 864 | 31 | 16,720 | 11,247 | 67.3 % | 67.8 % | 77.3 % | 19 % | 49.4 % | +17.0 pts | `re audit NVIDIA-NeMo/Switchyard --json` |
| openai/codex | 15,224 | 364 | 183,908 | 104,127 | 56.6 % | 55.8 % | 52.3 % | 6 % | 49.8 % | +6.4 pts | `re audit openai/codex --json` |
| openai/openai-agents-python | 2,748 | 7 | 99,709 | 90,365 | 90.6 % | 88.7 % | 83.6 % | 94 % | no shared window | — | `re audit openai/openai-agents-python --json` |
| OpenHands/extensions | 500 | 385 | 210,741 | 179,916 | 85.4 % | 77.5 % | 80.4 % | 36 % | 75.2 % | +10.2 pts | `re audit OpenHands/extensions --json` |
| OpenHands/OpenHands · rewritten | 9,499 | 3,168 | 1,204,188 | 461,625 | 38.3 % | 36.2 % | 0.0 % | 11 % | 34.5 % | +3.8 pts | `re audit OpenHands/OpenHands --json` |
| OpenHands/software-agent-sdk | 3,332 | 2,165 | 724,290 | 569,788 | 78.7 % | 75.6 % | 78.0 % | 8 % | 77.2 % | +1.4 pts | `re audit OpenHands/software-agent-sdk --json` |
| PrefectHQ/prefect | 19,104 | 2,054 | 526,751 | 424,217 | 80.5 % | 79.4 % | 88.7 % | 3 % | 78.4 % | +2.1 pts | `re audit PrefectHQ/prefect --json` |
| pydantic/pydantic-ai | 7,346 | 550 | 859,951 | 653,561 | 76.0 % | 77.9 % | 79.4 % | 51 % | 78.6 % | -2.6 pts | `re audit pydantic/pydantic-ai --json` |
| QwenLM/qwen-code | 13,469 | 621 | 731,443 | 589,414 | 80.6 % | 75.1 % | 55.3 % | 19 % | 68.0 % | +12.6 pts | `re audit QwenLM/qwen-code --json` |
| ray-project/ray | 32,864 | 1,411 | 1,052,076 | 688,007 | 65.4 % | 76.6 % | 89.7 % | 14 % | 72.0 % | -6.6 pts | `re audit ray-project/ray --json` |
| RooCodeInc/Roo-Code | 6,210 | 43 | 88,016 | 39,395 | 44.8 % | 57.0 % | 62.6 % | 67 % | 45.3 % | -0.6 pts | `re audit RooCodeInc/Roo-Code --json` |
| run-llama/llama_index | 8,040 | 40 | 9,714 | 8,944 | 92.1 % | 87.9 % | 98.1 % | 64 % | 86.5 % | -0.3 pts | `re audit run-llama/llama_index --json` |
| secdev/scapy | 5,827 | 98 | 12,774 | 12,127 | 94.9 % | 93.0 % | 98.8 % | 19 % | 89.2 % | +5.9 pts | `re audit secdev/scapy --json` |
| smithersai/smithers | 26,764 | 18,693 | 11,343,489 | 3,218,051 | 28.4 % | 36.9 % | 0.9 % | 30 % | 14.2 % | +14.2 pts | `re audit smithersai/smithers --json` |
| sst/opencode | 29,888 | 60 | 27,070 | 1,837 | 6.8 % | 6.5 % | 0.0 % | 41 % | 15.1 % | -8.9 pts | `re audit sst/opencode --json` |
| TracecatHQ/tracecat | 6,685 | 897 | 849,391 | 627,851 | 73.9 % | 72.3 % | 73.7 % | 3 % | 74.3 % | -0.3 pts | `re audit TracecatHQ/tracecat --json` |
| vercel/next.js | 37,166 | 310 | 89,466 | 71,389 | 79.8 % | 78.0 % | 82.8 % | 5 % | 60.5 % | +19.3 pts | `re audit vercel/next.js --json` |
| vllm-project/llm-compressor | 3,422 | 186 | 31,290 | 25,435 | 81.3 % | 76.1 % | 82.6 % | 17 % | 72.8 % | +8.5 pts | `re audit vllm-project/llm-compressor --json` |
| xing-shuyin/pi-web-ui | 2,163 | 55 | 9,875 | 7,003 | 70.9 % | 71.1 % | 75.5 % | 11 % | 49.3 % | +21.7 pts | `re audit xing-shuyin/pi-web-ui --json` |
| youknowone/pyre | 86,568 | 3,045 | 3,839,386 | 2,565,796 | 66.8 % | 64.6 % | 66.1 % | 8 % | 69.1 % | -2.3 pts | `re audit youknowone/pyre --json` |
| zed-industries/zed | 38,131 | 178 | 66,856 | 31,960 | 47.8 % | 52.5 % | 67.7 % | 12 % | 64.1 % | -16.3 pts | `re audit zed-industries/zed --json` |

## By agent, across aggregated repositories (alphabetical)

| Agent | Repositories | Commits | Introduced | Still at HEAD | Line-weighted |
|---|---:|---:|---:|---:|---:|
| ai | 2 | 88 | 6,787 | 6,230 | 91.8 % |
| aider | 4 | 11,167 | 375,563 | 234,814 | 62.5 % |
| antigravity | 1 | 3 | 1,860 | 1,582 | 85.1 % |
| claude-code | 53 | 34,116 | 24,236,131 | 11,465,583 | 47.3 % |
| copilot | 3 | 3,768 | 257,433 | 145,971 | 56.7 % |
| cursor | 38 | 1,357 | 4,460,176 | 671,427 | 15.1 % |
| devin | 17 | 12,726 | 4,912,582 | 2,991,125 | 60.9 % |
| gemini | 15 | 1,640 | 496,691 | 269,954 | 54.4 % |
| github-copilot | 40 | 6,562 | 4,229,121 | 3,011,533 | 71.2 % |
| grok | 1 | 737 | 1,122,150 | 763,328 | 68.0 % |
| grok-4.6 | 1 | 7 | 13,071 | 10,355 | 79.2 % |
| jules | 8 | 38 | 3,534 | 2,016 | 57.0 % |
| llm | 1 | 2,025 | 447,620 | 331,755 | 74.1 % |
| openai-codex | 26 | 5,679 | 2,242,492 | 1,371,394 | 61.2 % |
| opencode | 2 | 6 | 3,249 | 2,894 | 89.1 % |
| openhands | 5 | 5,132 | 1,717,752 | 858,256 | 50.0 % |
| pi | 2 | 40 | 3,994 | 2,788 | 69.8 % |

## Measured but not aggregated (fewer than 5 AI-tagged commits)

| Repository | Commits | AI-tagged | Introduced | Still at HEAD | Reproduce |
|---|---:|---:|---:|---:|---|
| openai/openai-python | 1,984 | 3 | 63 | 62 | `re audit openai/openai-python --json` |
| stackblitz/bolt.new | 101 | 0 | 0 | 0 | `re audit stackblitz/bolt.new --json` |

## Excluded from this report

- Shallow clones (history truncated; method v6 refuses them): none
- Audits that failed in this run: fern-api/fern, llvm/llvm-project, microsoft/vscode, richlander/dotnet-inspect
- Opted out by their maintainers (https://github.com/croviatrust/causari/blob/main/.github/survival-optout.txt): 0

## Where this measurement connected

The witness recorded, in 20 of 20 uploaded shard logs, 1 destination(s) over 128 connection(s): 1 allowed, 0 blocked, 0 failed, under an allowlist of 1 rule(s) in enforce mode. Every destination the witness saw is one the policy allows.

| Destination | Outcome | Connections | Bytes out | Bytes in |
|---|---|---:|---:|---:|
| github.com:443 | allowed | 128 | 466,248 | 34,542,288,530 |

Signed run sheet: https://causari.dev/reports/survival/2026/14/reach.sheet.json (profile crovia.pnx.v1, witness `urn:causari:survival-report:witness`, capture `proxy-connect`, disclosure `clear`).  
Policy: https://causari.dev/reports/survival/2026/14/egress-policy.json (source https://github.com/croviatrust/causari/blob/main/.github/egress-policy.json), bound in the sheet as `sha256:7a501cbe66356070f9c6c6a5372a8dd425be059bb2315a71bffcccff64692e21`.  
Verify: `tacet-pnx verify reach.sheet.json --policy egress-policy.json` or `re pnx verify reach.sheet.json --policy egress-policy.json`, or paste the sheet and the policy at https://croviatrust.com/registry/seal/verify/.  

Covered: the connection attempts in the shard logs that were uploaded and concatenated into this sheet. Not covered: any shard that uploaded no log; what the runner does outside the measurement step (checking out this repository, installing the tool, uploading the shard); and any connection that did not go through the witness. The record says where the measurement connected through the witness and how many bytes crossed, nothing about their content.

## Method

Method v6, causari 0.5.0. Detection from commit metadata only; survival from `git blame -w -M -C` at HEAD. Per-commit cap: a commit weighs at most the 95th percentile of per-commit introduced line counts in its repository, and never more than 10,000 lines. Sample floor: 5 VERIFIED commits. VERIFIED only; PROBABLE is listed but never summed. Full clones only. Baseline (method v3): the untagged lines of the same repository, by age; the gap is defined in the Baseline section. Details, limits and how to contest a number: https://causari.dev/method.

## What this report is, and is not

This report counts lines. For each repository it states how many lines were introduced by commits that carry machine-readable AI authorship metadata (trailers such as Co-Authored-By naming an agent, bot author identities, aider markers, and, from method v4, git-ai notes that name a non-empty tool; method v3 counted any git-ai note), and how many of those lines git blame still attributes to those commits at HEAD, under the method version stated on the page (blame with -w -M -C, a per-commit weight cap, a sample floor, full clones only; from method v3 the untagged lines of the same repository, in the matched age windows, stand next to the AI-tagged ones). Every row is reproducible with one command.

It is not a quality judgement, a productivity measure, total AI usage, proof of authorship, a security finding, a correctness finding, or a causal effect of AI. Deleted lines include removed features and rewritten prototypes; surviving lines include dead code. It is not a sample of all AI-assisted code: inline completions leave no trace in git, untagged agent commits are invisible, and the repositories were selected, not drawn at random: 30 hand-picked and 34 found by GitHub commit search as public repositories with at least 5 commits carrying the same AI authorship metadata and at least 100 stars, most-starred first (discovered 2026-09-27); the selection rule and the counts behind it are public. The latest discovery run did not finish, and this list was not replaced. The intervals describe the sampled repositories only.

Prior measurement work asks related questions with different instruments. GitClear publishes churn reports built from code-change patterns across the repositories it analyses; arXiv 2601.16809 ("Will It Survive?") follows the modification of agent-authored code in 201 projects with its own detector and finds that such code is modified less often than human-written code. This report does not reproduce either method and does not adjudicate between them: it publishes counts from git metadata alone, with the method version, the tool version and the exact bytes behind every number, so that the three can be read side by side.

## Cite

Crovia Trust. Survival Report #14 (2026-12-14). https://causari.dev/reports/survival/2026/14/ DOI 10.5281/zenodo.25221048
