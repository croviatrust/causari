# Survival Report #16 — 2026-12-28

Counts of surviving lines from AI-tagged commits in 59 open-source repositories, measured with causari 0.5.0, method v6. Counts, not grades: no rank, no verdict; rows are alphabetical.

Page: https://causari.dev/reports/survival/2026/16/  
Data: https://causari.dev/reports/survival/2026/16/report.json  
Feed: https://causari.dev/reports/survival/feed.xml  
Licence: CC-BY-4.0  
DOI: https://doi.org/10.5281/zenodo.25726374  

## Aggregate

26,371,990 of 50,832,100 lines introduced by 101,135 AI-tagged commits in 59 open-source repositories are still at HEAD (51.9 %). 95 % interval over the sampled repositories: 40.5 % to 66.2 %.

- Repositories aggregated: 59
- Commits in those repositories (no merges): 1,017,428
- AI-tagged (VERIFIED) commits: 101,135
- Lines introduced by them: 50,832,100
- Still attributed to them at HEAD: 26,371,990
- Line-weighted ratio: 51.9 %
- 95 % bootstrap interval over the sampled repositories: 40.5 % to 66.2 %
- Median of per-repository capped ratios: 73.3 %
- 95 % bootstrap interval on that median: 68.8 % to 75.7 %

95 % percentile interval from 2000 bootstrap resamples of the 59 aggregated repositories (with replacement, seed 16). It describes the sampled repositories, not all AI-assisted code, and not the repositories not in this sample.


## Baseline: the same repositories' untagged lines, in the matched age windows

gap = AI-tagged line-weighted survival minus untagged survival re-weighted to the age mix of the AI-tagged lines of the same repository, over age windows where both cohorts hold at least 5 commits, computed inside each repository; untagged = commits with no machine-readable AI signal (human-written, inline-completed and untagged-agent code alike); age = commit date to HEAD date. A negative gap means AI-tagged lines survive less than untagged lines in the matched age windows of the same repository.

- Repositories with an age-matched gap: 58 of 59 with a baseline
- Median gap across them: +2.7 pts
- 95 % bootstrap interval on that median: +0.5 pts to +4.9 pts
- Gaps below zero: 21 · above zero: 37
- Cleared or rewritten (more than 50% of the repository's commits predate the oldest line still at HEAD): OpenHands/OpenHands. Nothing from before that date survives in them, tagged or not; their rows measure the rewrite as much as the code.

Age windows, counts summed across the repositories with a baseline, one row per age window; one large repository can dominate a window, so no gap is computed from these rows: the gap is computed inside each repository and only its median crosses repositories.

| Line age | AI-tagged commits | AI-tagged lines | Still at HEAD | AI-tagged | Untagged commits | Untagged lines | Still at HEAD | Untagged |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0–30 d | 8,053 | 4,901,572 | 3,541,451 | 72.3 % | 30,946 | 51,952,292 | 47,938,731 | 92.3 % |
| 30–90 d | 28,374 | 14,814,132 | 10,281,459 | 69.4 % | 47,164 | 70,229,078 | 60,784,550 | 86.6 % |
| 90–180 d | 24,286 | 13,953,942 | 5,341,388 | 38.3 % | 62,063 | 38,882,808 | 18,920,998 | 48.7 % |
| 180–365 d | 24,477 | 14,205,377 | 5,643,578 | 39.7 % | 102,097 | 59,965,335 | 42,617,380 | 71.1 % |
| 365–730 d | 12,730 | 2,862,855 | 1,530,432 | 53.5 % | 143,255 | 23,885,409 | 10,795,582 | 45.2 % |
| 730+ d | 3,215 | 94,222 | 33,682 | 35.7 % | 530,508 | 88,025,597 | 20,633,528 | 23.4 % |

## Repositories (alphabetical)

| Repository | Commits | AI-tagged | Introduced | Still at HEAD | Line-weighted | Capped | Median per commit | Largest commit | Untagged, matched windows | Gap | Reproduce |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Aider-AI/aider | 12,461 | 11,156 | 374,687 | 234,788 | 62.7 % | 41.6 % | 32.4 % | 27 % | 52.7 % | +10.0 pts | `re audit Aider-AI/aider --json` |
| airbytehq/airbyte | 57,549 | 3,598 | 1,370,824 | 606,181 | 44.2 % | 75.4 % | 84.5 % | 36 % | 33.4 % | +10.8 pts | `re audit airbytehq/airbyte --json` |
| anthropics/anthropic-sdk-python | 2,117 | 81 | 23,682 | 19,436 | 82.1 % | 73.6 % | 78.9 % | 59 % | 86.4 % | -4.2 pts | `re audit anthropics/anthropic-sdk-python --json` |
| anthropics/anthropic-sdk-typescript | 2,048 | 97 | 33,286 | 28,507 | 85.6 % | 80.9 % | 87.5 % | 47 % | 81.6 % | +5.0 pts | `re audit anthropics/anthropic-sdk-typescript --json` |
| anthropics/claude-code | 1,191 | 85 | 32,168 | 1,818 | 5.7 % | 20.2 % | 2.7 % | 68 % | 56.9 % | -51.3 pts | `re audit anthropics/claude-code --json` |
| apache/fluss | 2,678 | 116 | 63,132 | 52,858 | 83.7 % | 83.2 % | 87.6 % | 8 % | 81.3 % | +2.4 pts | `re audit apache/fluss --json` |
| apache/spark | 50,319 | 19 | 1,379 | 1,148 | 83.2 % | 83.2 % | 94.1 % | 19 % | 79.1 % | +10.2 pts | `re audit apache/spark --json` |
| apache/texera | 7,763 | 671 | 270,518 | 200,875 | 74.3 % | 76.3 % | 82.8 % | 6 % | 73.2 % | +1.0 pts | `re audit apache/texera --json` |
| BerriAI/litellm | 51,181 | 9,193 | 3,691,535 | 2,480,256 | 67.2 % | 71.1 % | 73.2 % | 2 % | 67.5 % | -0.3 pts | `re audit BerriAI/litellm --json` |
| browser-use/browser-use | 7,732 | 880 | 63,829 | 36,466 | 57.1 % | 57.7 % | 74.5 % | 6 % | 5.4 % | +51.8 pts | `re audit browser-use/browser-use --json` |
| cfug/flutter.cn | 10,799 | 170 | 73,788 | 57,908 | 78.5 % | 74.0 % | 85.7 % | 44 % | 67.8 % | +10.7 pts | `re audit cfug/flutter.cn --json` |
| cline/cline | 7,723 | 169 | 128,647 | 91,960 | 71.5 % | 71.3 % | 73.6 % | 11 % | 57.0 % | +13.9 pts | `re audit cline/cline --json` |
| cloudflare/workers-sdk | 9,283 | 266 | 115,061 | 86,687 | 75.3 % | 74.0 % | 70.9 % | 6 % | 70.9 % | +4.4 pts | `re audit cloudflare/workers-sdk --json` |
| continuedev/continue | 16,266 | 228 | 27,756 | 17,961 | 64.7 % | 63.4 % | 66.8 % | 11 % | 57.7 % | +7.0 pts | `re audit continuedev/continue --json` |
| cozystack/cozystack | 6,948 | 4,160 | 976,089 | 744,877 | 76.3 % | 78.0 % | 83.3 % | 4 % | 81.1 % | -4.7 pts | `re audit cozystack/cozystack --json` |
| crewAIInc/crewAI | 3,407 | 445 | 3,471,840 | 263,980 | 7.6 % | 83.8 % | 91.7 % | 93 % | 70.2 % | -62.6 pts | `re audit crewAIInc/crewAI --json` |
| croviatrust/causari | 327 | 17 | 6,412 | 4,948 | 77.2 % | 77.2 % | 93.2 % | 24 % | 82.3 % | -4.7 pts | `re audit croviatrust/causari --json` |
| danny-avila/LibreChat | 9,357 | 117 | 90,363 | 81,169 | 89.8 % | 87.0 % | 83.8 % | 23 % | 83.0 % | +6.8 pts | `re audit danny-avila/LibreChat --json` |
| fastrepl/anarlog | 11,118 | 1,568 | 871,233 | 233,696 | 26.8 % | 20.5 % | 0.0 % | 14 % | 25.3 % | +1.6 pts | `re audit fastrepl/anarlog --json` |
| flutter/flutter | 91,075 | 172 | 89,378 | 18,650 | 20.9 % | 58.8 % | 79.9 % | 37 % | 38.9 % | -18.1 pts | `re audit flutter/flutter --json` |
| flutter/website | 8,782 | 164 | 52,860 | 44,081 | 83.4 % | 79.0 % | 87.9 % | 62 % | 62.9 % | +20.5 pts | `re audit flutter/website --json` |
| ghostty-org/ghostty | 14,392 | 135 | 12,454 | 8,591 | 69.0 % | 68.4 % | 74.7 % | 17 % | 65.3 % | +3.8 pts | `re audit ghostty-org/ghostty --json` |
| github/gh-aw-mcpg | 6,818 | 6,112 | 557,236 | 300,456 | 53.9 % | 60.8 % | 68.3 % | 3 % | 44.0 % | +9.9 pts | `re audit github/gh-aw-mcpg --json` |
| google-gemini/gemini-cli | 6,686 | 354 | 76,440 | 50,014 | 65.4 % | 64.1 % | 63.4 % | 4 % | 71.3 % | -5.9 pts | `re audit google-gemini/gemini-cli --json` |
| google/sam | 2,415 | 42 | 265 | 98 | 37.0 % | 43.4 % | 0.0 % | 66 % | 31.5 % | +5.2 pts | `re audit google/sam --json` |
| GoogleCloudPlatform/scion | 10,481 | 88 | 25,255 | 20,351 | 80.6 % | 72.5 % | 69.2 % | 34 % | 81.7 % | -1.1 pts | `re audit GoogleCloudPlatform/scion --json` |
| jdubois/boot-ui | 2,654 | 2,094 | 1,504,737 | 1,110,143 | 73.8 % | 79.1 % | 82.2 % | 8 % | 78.4 % | -4.6 pts | `re audit jdubois/boot-ui --json` |
| langchain-ai/langchain | 17,341 | 43 | 7,289 | 5,359 | 73.5 % | 69.3 % | 84.8 % | 24 % | 55.3 % | +14.8 pts | `re audit langchain-ai/langchain --json` |
| langgenius/dify | 16,860 | 790 | 1,441,315 | 721,845 | 50.1 % | 44.3 % | 43.6 % | 23 % | 48.9 % | +1.1 pts | `re audit langgenius/dify --json` |
| lidge-ai/cli-jaw | 5,766 | 1,361 | 445,819 | 195,421 | 43.8 % | 74.3 % | 66.7 % | 47 % | 63.9 % | -20.1 pts | `re audit lidge-ai/cli-jaw --json` |
| lidge-ai/ima2-gen | 2,980 | 455 | 127,661 | 46,283 | 36.3 % | 52.2 % | 57.0 % | 19 % | 55.3 % | -19.2 pts | `re audit lidge-ai/ima2-gen --json` |
| lobehub/lobe-chat | 18,179 | 4,231 | 5,212,515 | 2,509,659 | 48.1 % | 67.0 % | 80.0 % | 7 % | 54.5 % | -6.4 pts | `re audit lobehub/lobe-chat --json` |
| managarm/managarm | 7,788 | 1,794 | 108,811 | 84,750 | 77.9 % | 77.8 % | 88.6 % | 3 % | 76.6 % | +1.3 pts | `re audit managarm/managarm --json` |
| mem0ai/mem0 | 2,664 | 97 | 37,133 | 23,885 | 64.3 % | 64.5 % | 82.8 % | 9 % | 69.6 % | -5.2 pts | `re audit mem0ai/mem0 --json` |
| microsoft/BCApps | 5,210 | 1,246 | 781,158 | 661,411 | 84.7 % | 80.2 % | 85.0 % | 14 % | 85.4 % | -0.7 pts | `re audit microsoft/BCApps --json` |
| microsoft/vscode | 155,855 | 12,960 | 4,697,352 | 3,358,794 | 71.5 % | 73.3 % | 78.5 % | 19 % | 65.5 % | +6.0 pts | `re audit microsoft/vscode --json` |
| microsoft/vscode-copilot-chat | 3,713 | 336 | 995,871 | 938,654 | 94.3 % | 69.0 % | 76.3 % | 88 % | 55.7 % | +38.6 pts | `re audit microsoft/vscode-copilot-chat --json` |
| NovaSky-AI/SkyRL | 1,567 | 590 | 224,950 | 181,766 | 80.8 % | 80.2 % | 84.8 % | 2 % | 65.9 % | +14.9 pts | `re audit NovaSky-AI/SkyRL --json` |
| NVIDIA-NeMo/Switchyard | 904 | 33 | 17,628 | 12,020 | 68.2 % | 68.8 % | 78.4 % | 18 % | 52.0 % | +14.2 pts | `re audit NVIDIA-NeMo/Switchyard --json` |
| openai/codex | 15,841 | 364 | 183,908 | 103,026 | 56.0 % | 55.4 % | 51.6 % | 6 % | 50.6 % | +5.2 pts | `re audit openai/codex --json` |
| openai/openai-agents-python | 2,934 | 9 | 99,727 | 90,221 | 90.5 % | 89.8 % | 92.5 % | 94 % | no shared window | — | `re audit openai/openai-agents-python --json` |
| OpenHands/extensions | 503 | 385 | 210,741 | 179,900 | 85.4 % | 77.5 % | 80.4 % | 36 % | 80.8 % | +4.5 pts | `re audit OpenHands/extensions --json` |
| OpenHands/OpenHands · rewritten | 9,652 | 3,226 | 1,234,271 | 484,748 | 39.3 % | 37.4 % | 0.0 % | 11 % | 35.6 % | +3.7 pts | `re audit OpenHands/OpenHands --json` |
| OpenHands/software-agent-sdk | 3,426 | 2,217 | 743,531 | 585,081 | 78.7 % | 75.7 % | 78.4 % | 7 % | 77.5 % | +1.2 pts | `re audit OpenHands/software-agent-sdk --json` |
| PrefectHQ/prefect | 19,207 | 2,106 | 536,538 | 431,881 | 80.5 % | 79.4 % | 88.9 % | 3 % | 77.2 % | +3.3 pts | `re audit PrefectHQ/prefect --json` |
| pydantic/pydantic-ai | 8,392 | 599 | 933,161 | 714,704 | 76.6 % | 78.9 % | 80.3 % | 47 % | 75.4 % | +1.2 pts | `re audit pydantic/pydantic-ai --json` |
| QwenLM/qwen-code | 15,350 | 637 | 760,268 | 605,156 | 79.6 % | 74.8 % | 53.2 % | 18 % | 68.5 % | +11.1 pts | `re audit QwenLM/qwen-code --json` |
| ray-project/ray | 32,992 | 1,475 | 1,111,906 | 725,201 | 65.2 % | 76.1 % | 89.2 % | 13 % | 68.6 % | -3.3 pts | `re audit ray-project/ray --json` |
| RooCodeInc/Roo-Code | 6,210 | 43 | 88,016 | 39,395 | 44.8 % | 57.0 % | 62.6 % | 67 % | 45.3 % | -0.6 pts | `re audit RooCodeInc/Roo-Code --json` |
| run-llama/llama_index | 8,045 | 40 | 9,714 | 8,943 | 92.1 % | 87.9 % | 97.5 % | 64 % | 86.2 % | +0.0 pts | `re audit run-llama/llama_index --json` |
| secdev/scapy | 5,850 | 105 | 12,875 | 12,248 | 95.1 % | 93.1 % | 99.7 % | 19 % | 90.5 % | +4.8 pts | `re audit secdev/scapy --json` |
| smithersai/smithers | 29,142 | 18,719 | 11,353,064 | 3,212,636 | 28.3 % | 36.8 % | 0.7 % | 30 % | 25.4 % | +2.9 pts | `re audit smithersai/smithers --json` |
| sst/opencode | 32,482 | 61 | 27,094 | 1,846 | 6.8 % | 6.6 % | 0.0 % | 41 % | 16.2 % | -9.4 pts | `re audit sst/opencode --json` |
| TracecatHQ/tracecat | 6,741 | 936 | 928,384 | 674,540 | 72.7 % | 71.5 % | 72.7 % | 3 % | 75.0 % | -2.4 pts | `re audit TracecatHQ/tracecat --json` |
| vercel/next.js | 37,434 | 318 | 90,468 | 71,311 | 78.8 % | 77.0 % | 81.8 % | 5 % | 60.3 % | +18.6 pts | `re audit vercel/next.js --json` |
| vllm-project/llm-compressor | 3,441 | 188 | 31,598 | 25,645 | 81.2 % | 76.0 % | 82.6 % | 17 % | 71.6 % | +9.6 pts | `re audit vllm-project/llm-compressor --json` |
| xing-shuyin/pi-web-ui | 2,298 | 55 | 9,875 | 6,740 | 68.3 % | 68.4 % | 72.3 % | 11 % | 51.6 % | +16.7 pts | `re audit xing-shuyin/pi-web-ui --json` |
| youknowone/pyre | 86,909 | 3,340 | 4,297,735 | 2,829,315 | 65.8 % | 63.8 % | 65.1 % | 7 % | 66.1 % | -0.3 pts | `re audit youknowone/pyre --json` |
| zed-industries/zed | 38,182 | 179 | 66,870 | 31,703 | 47.4 % | 52.0 % | 67.4 % | 12 % | 63.1 % | -15.7 pts | `re audit zed-industries/zed --json` |

## By agent, across aggregated repositories (alphabetical)

| Agent | Repositories | Commits | Introduced | Still at HEAD | Line-weighted |
|---|---:|---:|---:|---:|---:|
| ai | 2 | 95 | 6,888 | 6,327 | 91.9 % |
| aider | 4 | 11,167 | 375,563 | 234,814 | 62.5 % |
| antigravity | 1 | 23 | 37,313 | 30,922 | 82.9 % |
| claude-code | 54 | 35,307 | 25,107,763 | 11,986,939 | 47.7 % |
| copilot | 4 | 4,254 | 267,634 | 149,640 | 55.9 % |
| cursor | 39 | 1,385 | 4,488,437 | 691,856 | 15.4 % |
| devin | 17 | 13,892 | 5,277,663 | 3,261,203 | 61.8 % |
| gemini | 17 | 1,650 | 504,309 | 268,919 | 53.3 % |
| github-copilot | 41 | 19,230 | 8,981,236 | 6,400,597 | 71.3 % |
| grok | 1 | 794 | 1,189,681 | 779,706 | 65.5 % |
| grok-4.6 | 1 | 11 | 17,239 | 12,273 | 71.2 % |
| grok-grok-4.6 | 1 | 5 | 4,508 | 3,089 | 68.5 % |
| jules | 8 | 38 | 3,534 | 2,005 | 56.7 % |
| llm | 1 | 2,344 | 548,436 | 419,482 | 76.5 % |
| openai-codex | 26 | 5,701 | 2,270,715 | 1,239,829 | 54.6 % |
| opencode | 2 | 6 | 3,249 | 2,893 | 89.0 % |
| openhands | 5 | 5,191 | 1,743,030 | 877,974 | 50.4 % |
| pi | 2 | 42 | 4,902 | 3,522 | 71.8 % |

## Measured but not aggregated (fewer than 5 AI-tagged commits)

| Repository | Commits | AI-tagged | Introduced | Still at HEAD | Reproduce |
|---|---:|---:|---:|---:|---|
| openai/openai-python | 2,107 | 3 | 63 | 62 | `re audit openai/openai-python --json` |
| stackblitz/bolt.new | 101 | 0 | 0 | 0 | `re audit stackblitz/bolt.new --json` |

## Excluded from this report

- Shallow clones (history truncated; method v6 refuses them): none
- Audits that failed in this run: fern-api/fern, llvm/llvm-project, richlander/dotnet-inspect
- Opted out by their maintainers (https://github.com/croviatrust/causari/blob/main/.github/survival-optout.txt): 0

## Where this measurement connected

The witness recorded, in 20 of 20 uploaded shard logs, 1 destination(s) over 128 connection(s): 1 allowed, 0 blocked, 0 failed, under an allowlist of 1 rule(s) in enforce mode. Every destination the witness saw is one the policy allows.

| Destination | Outcome | Connections | Bytes out | Bytes in |
|---|---|---:|---:|---:|
| github.com:443 | allowed | 128 | 470,185 | 35,325,274,611 |

Signed run sheet: https://causari.dev/reports/survival/2026/16/reach.sheet.json (profile crovia.pnx.v1, witness `urn:causari:survival-report:witness`, capture `proxy-connect`, disclosure `clear`).  
Policy: https://causari.dev/reports/survival/2026/16/egress-policy.json (source https://github.com/croviatrust/causari/blob/main/.github/egress-policy.json), bound in the sheet as `sha256:7a501cbe66356070f9c6c6a5372a8dd425be059bb2315a71bffcccff64692e21`.  
Verify: `tacet-pnx verify reach.sheet.json --policy egress-policy.json` or `re pnx verify reach.sheet.json --policy egress-policy.json`, or paste the sheet and the policy at https://croviatrust.com/registry/seal/verify/.  

Covered: the connection attempts in the shard logs that were uploaded and concatenated into this sheet. Not covered: any shard that uploaded no log; what the runner does outside the measurement step (checking out this repository, installing the tool, uploading the shard); and any connection that did not go through the witness. The record says where the measurement connected through the witness and how many bytes crossed, nothing about their content.

## Method

Method v6, causari 0.5.0. Detection from commit metadata only; survival from `git blame -w -M -C` at HEAD. Per-commit cap: a commit weighs at most the 95th percentile of per-commit introduced line counts in its repository, and never more than 10,000 lines. Sample floor: 5 VERIFIED commits. VERIFIED only; PROBABLE is listed but never summed. Full clones only. Baseline (method v3): the untagged lines of the same repository, by age; the gap is defined in the Baseline section. Details, limits and how to contest a number: https://causari.dev/method.

## What this report is, and is not

This report counts lines. For each repository it states how many lines were introduced by commits that carry machine-readable AI authorship metadata (trailers such as Co-Authored-By naming an agent, bot author identities, aider markers, and, from method v4, git-ai notes that name a non-empty tool; method v3 counted any git-ai note), and how many of those lines git blame still attributes to those commits at HEAD, under the method version stated on the page (blame with -w -M -C, a per-commit weight cap, a sample floor, full clones only; from method v3 the untagged lines of the same repository, in the matched age windows, stand next to the AI-tagged ones). Every row is reproducible with one command.

It is not a quality judgement, a productivity measure, total AI usage, proof of authorship, a security finding, a correctness finding, or a causal effect of AI. Deleted lines include removed features and rewritten prototypes; surviving lines include dead code. It is not a sample of all AI-assisted code: inline completions leave no trace in git, untagged agent commits are invisible, and the repositories were selected, not drawn at random: 30 hand-picked and 34 found by GitHub commit search as public repositories with at least 5 commits carrying the same AI authorship metadata and at least 100 stars, most-starred first (discovered 2026-09-27); the selection rule and the counts behind it are public. The latest discovery run did not finish, and this list was not replaced. The intervals describe the sampled repositories only.

Prior measurement work asks related questions with different instruments. GitClear publishes churn reports built from code-change patterns across the repositories it analyses; arXiv 2601.16809 ("Will It Survive?") follows the modification of agent-authored code in 201 projects with its own detector and finds that such code is modified less often than human-written code. This report does not reproduce either method and does not adjudicate between them: it publishes counts from git metadata alone, with the method version, the tool version and the exact bytes behind every number, so that the three can be read side by side.

## Cite

Crovia Trust. Survival Report #16 (2026-12-28). https://causari.dev/reports/survival/2026/16/ DOI 10.5281/zenodo.25726374
